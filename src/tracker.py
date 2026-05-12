import cv2
import numpy as np
from ultralytics import YOLO
import json
import os
from collections import Counter
from sklearn.cluster import KMeans

# --- KONFIGURATION ---
INPUT_VIDEO = "input.mp4"
OUTPUT_JSON = "outputs/unity_pro_data.json"
OUTPUT_VIDEO = "outputs/debug_preview.mp4"
os.makedirs("outputs", exist_ok=True)

# Welt-Koordinaten (Meter) - Standardfeld 105x68m
WORLD_REFS = {
    1: [0.0, 0.0], 15: [52.5, 0.0], 27: [105.0, 0.0], 
    16: [52.5, 34.0], 6: [0.0, 68.0], 32: [105.0, 68.0]
}

def get_player_stats(player_crop):
    """Extrahiert Trikotfarbe (HSV) aus dem Zentrum."""
    if player_crop.size == 0: return None, None, None
    hsv = cv2.cvtColor(player_crop, cv2.COLOR_BGR2HSV)
    h, w, _ = hsv.shape
    roi = hsv[int(h*0.35):int(h*0.55), int(w*0.35):int(w*0.65)] 
    avg_color = cv2.mean(roi)
    return avg_color[0], avg_color[1], avg_color[2]

def process_ultimate_system():
    # --- PHASE 1: INITIALISIERUNG ---
    print(f"\n[PHASE 1/5] Initialisierung...")
    m_pitch = YOLO("models/pitchDetection.pt")
    m_players = YOLO("models/player_detector.pt")
    cap = cv2.VideoCapture(INPUT_VIDEO)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w_img = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    h_img = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    player_storage = {} 
    frames_cache = []
    frame_idx = 0

    # --- PHASE 2: TRACKING & SCAN ---
    print(f"\n[PHASE 2/5] Deep Scan & Tracking läuft...")
    while cap.isOpened():
        success, frame = cap.read()
        if not success: break

        res_s = m_players.track(frame, persist=True, tracker="botsort.yaml", conf=0.3, verbose=False)[0]
        res_p = m_pitch.predict(frame, conf=0.4, verbose=False)[0]
        current_frame = {"boxes": [], "ids": [], "h": None, "kpts": None}
        
        # Homographie
        v_pts, w_pts = [], []
        if res_p.keypoints is not None:
            current_frame["kpts"] = res_p.keypoints.data[0].cpu().numpy()
            for i, kpt in enumerate(current_frame["kpts"]):
                if kpt[2] > 0.6 and (i+1) in WORLD_REFS:
                    v_pts.append([kpt[0], kpt[1]]), w_pts.append(WORLD_REFS[i+1])
        if len(v_pts) >= 4:
            current_frame["h"], _ = cv2.findHomography(np.array(v_pts), np.array(w_pts), cv2.RANSAC, 3.0)

        # Spieler erfassen
        if res_s.boxes is not None and res_s.boxes.id is not None:
            boxes = res_s.boxes.xyxy.cpu().numpy()
            ids = res_s.boxes.id.cpu().numpy().astype(int)
            for box, p_id in zip(boxes, ids):
                if (box[2]-box[0])*(box[3]-box[1]) < 350: continue 

                if p_id not in player_storage:
                    player_storage[p_id] = {"h": [], "s": [], "v": [], "x": [], "z": [], "f": []}
                
                h, s, v = get_player_stats(frame[int(box[1]):int(box[3]), int(box[0]):int(box[2])])
                if h is not None:
                    player_storage[p_id]["h"].append(h); player_storage[p_id]["s"].append(s); player_storage[p_id]["v"].append(v)
                
                if current_frame["h"] is not None:
                    px = np.array([(box[0]+box[2])/2, box[3], 1.0]).reshape(3,1)
                    world = np.dot(current_frame["h"], px)
                    wz = world[2].item()
                    if abs(wz) > 1e-9:
                        player_storage[p_id]["x"].append(world[0].item()/wz)
                        player_storage[p_id]["z"].append(world[1].item()/wz)
                        player_storage[p_id]["f"].append(frame_idx)
                
                current_frame["boxes"].append(box); current_frame["ids"].append(p_id)

        frames_cache.append(current_frame)
        frame_idx += 1
        if frame_idx % 100 == 0: print(f" STATUS: {frame_idx}/{total_frames} Frames verarbeitet...")

    # --- PHASE 3: ROLLEN-LOGIK (FIXED KMEANS) ---
    print(f"\n[PHASE 3/5] Rollen-Zuweisung & Clustering...")
    
    # 1. Goalkeeper Reservierung (Strengere Zonen: 7m statt 12m)
    gk_l, gk_r = None, None
    pot_l, pot_r = [], []
    for pid, d in player_storage.items():
        if not d["x"]: continue
        ax = np.mean(d["x"])
        if ax < 7.0: pot_l.append((pid, len(d["f"])))
        if ax > 98.0: pot_r.append((pid, len(d["f"])))
    if pot_l: gk_l = max(pot_l, key=lambda x: x[1])[0]
    if pot_r: gk_r = max(pot_r, key=lambda x: x[1])[0]

    # 2. Dynamisches Clustering
    other_stats = []
    other_ids = []
    for pid in player_storage:
        if pid in [gk_l, gk_r]: continue
        if player_storage[pid]["h"]:
            avg_h = np.median(player_storage[pid]["h"])
            avg_s = np.median(player_storage[pid]["s"])
            avg_v = np.median(player_storage[pid]["v"])
            other_stats.append([avg_h, avg_s, avg_v])
            other_ids.append(pid)

    num_samples = len(other_stats)
    final_labels = {}
    
    if num_samples > 0:
        n_clusters = min(3, num_samples) # Dynamisch: Max 3, aber nie mehr als Samples
        print(f" STATUS: Starte KMeans mit {num_samples} Samples und n_clusters={n_clusters}")
        kmeans = KMeans(n_clusters=n_clusters, n_init=10).fit(np.array(other_stats))
        
        # Schiedsrichter finden (kleinstes Cluster nur bei n=3)
        counts = Counter(kmeans.labels_)
        ref_cluster = sorted(counts.items(), key=lambda x: x[1])[0][0] if n_clusters == 3 else -1

        for i, pid in enumerate(other_ids):
            c_idx = kmeans.labels_[i]
            if c_idx == ref_cluster:
                final_labels[pid] = "REFEREE"
            else:
                final_labels[pid] = "TEAM_WHITE" if other_stats[i][1] < 75 else "TEAM_COLORED"
    
    # Goalkeeper Labels hinzufügen
    if gk_l: final_labels[gk_l] = "GK_LEFT"
    if gk_r: final_labels[gk_r] = "GK_RIGHT"

    # --- PHASE 4 & 5: EXPORT ---
    print(f"\n[PHASE 4/5] Post-Processing & Export...")
    valid_ids = [pid for pid, d in player_storage.items() if len(d["f"]) > (fps * 0.4)]
    
    final_json = []
    out_video = cv2.VideoWriter(OUTPUT_VIDEO, cv2.VideoWriter_fourcc(*'mp4v'), fps, (w_img, h_img))
    
    cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
    for f_idx, cache in enumerate(frames_cache):
        ret, frame = cap.read()
        if not ret: break
        f_json = {"f": f_idx, "p": []}
        
        for box, p_id in zip(cache["boxes"], cache["ids"]):
            if p_id not in valid_ids: continue
            label = final_labels.get(p_id, "PLAYER")
            
            if p_id in player_storage and f_idx in player_storage[p_id]["f"]:
                idx = player_storage[p_id]["f"].index(f_idx)
                f_json["p"].append({
                    "id": int(p_id), "t": str(label),
                    "x": round(float(player_storage[p_id]["x"][idx]), 2),
                    "z": round(float(player_storage[p_id]["z"][idx]), 2)
                })
                # Zeichnen für Debug-Video
                c = (0, 255, 0) if "GK" in label else (255, 255, 255)
                cv2.rectangle(frame, (int(box[0]), int(box[1])), (int(box[2]), int(box[3])), c, 2)
                cv2.putText(frame, f"{label} {p_id}", (int(box[0]), int(box[1]-5)), 0, 0.5, c, 2)

        final_json.append(f_json)
        out_video.write(frame)

    with open(OUTPUT_JSON, "w") as f: json.dump(final_json, f)
    cap.release(); out_video.release()
    print(f"\n[FERTIG] Datei: {OUTPUT_JSON}")

if __name__ == "__main__":
    process_ultimate_system()