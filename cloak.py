import cv2
import numpy as np
from collections import deque
import time

def select_camera():
    """
    Try to open different camera indices until one works.
    Laptop = 0, USB cam often = 1 or 2.
    """
    for idx in range(3):  # check first 3 indices
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print(f"✅ Using camera index {idx}")
            return cap
        cap.release()
    print("❌ No working camera found.")
    return None

def capture_background(cap, num_frames=60):
    """
    Capture and return a stable background by averaging several frames.
    Ask user to move out of frame while this runs.
    """
    frames = deque(maxlen=num_frames)
    for _ in range(num_frames):
        ok, frame = cap.read()
        if not ok:
            continue
        frame = cv2.flip(frame, 1)  # mirror for natural webcam feel
        frames.append(frame.astype(np.float32))

        # HUD during background capture
        cv2.putText(frame, "Capturing background... Please move out of frame",
                    (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(frame, "Capturing background... Please move out of frame",
                    (12, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
        cv2.imshow("Invisibility Cloak", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    if len(frames) == 0:
        return None

    avg = np.mean(frames, axis=0).astype(np.uint8)
    return avg

def build_red_mask(hsv):
    """
    Create a robust binary mask for red regions in HSV.
    """
    # Lower red range
    lower1 = np.array([0, 120, 70], dtype=np.uint8)
    upper1 = np.array([10, 255, 255], dtype=np.uint8)

    # Upper red range
    lower2 = np.array([170, 120, 70], dtype=np.uint8)
    upper2 = np.array([180, 255, 255], dtype=np.uint8)

    mask1 = cv2.inRange(hsv, lower1, upper1)
    mask2 = cv2.inRange(hsv, lower2, upper2)
    mask = mask1 | mask2

    # Morphological clean-up
    kernel = np.ones((3, 3), np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=2)
    mask = cv2.morphologyEx(mask, cv2.MORPH_DILATE, kernel, iterations=1)

    # Smooth edges
    mask = cv2.GaussianBlur(mask, (7, 7), 0)
    return mask

def main():
    # --- Open camera safely
    cap = select_camera()
    if cap is None:
        return

    # Set higher resolution (HD)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    time.sleep(2)  # Warm-up

    # Auto-capture background
    background = capture_background(cap, num_frames=60)
    if background is None:
        print("Error: Failed to capture background.")
        cap.release()
        cv2.destroyAllWindows()
        return

    # Video writer (off by default)
    writer = None
    recording = False
    fourcc = cv2.VideoWriter_fourcc(*'XVID')  # widely supported .avi
    fps = 30.0

    print("Controls: [b]=recapture background, [r]=toggle record, [q]=quit")

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)  # mirror view

        # Ensure background matches current frame size
        if background.shape != frame.shape:
            background = cv2.resize(background, (frame.shape[1], frame.shape[0]))

        # Convert to HSV and create mask for red cloak
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        red_mask = build_red_mask(hsv)

        # Inverse mask: areas that are NOT red
        inv_mask = cv2.bitwise_not(red_mask)

        # Segment cloak area from background
        cloak_area = cv2.bitwise_and(background, background, mask=red_mask)

        # Keep non-cloak parts from current frame
        non_cloak_area = cv2.bitwise_and(frame, frame, mask=inv_mask)

        # Combine results
        final = cv2.addWeighted(cloak_area, 1, non_cloak_area, 1, 0)

        # HUD overlay
        hud = final.copy()
        status = []
        status.append("Press [b] to recapture background")
        status.append(f"[r]ecord: {'ON' if recording else 'OFF'}  |  [q]uit")
        y = 28
        for s in status:
            cv2.putText(hud, s, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 4, cv2.LINE_AA)
            cv2.putText(hud, s, (12, y), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2, cv2.LINE_AA)
            y += 30

        cv2.imshow("Invisibility Cloak", hud)

        # Handle recording
        if recording:
            if writer is None:
                h, w = final.shape[:2]
                writer = cv2.VideoWriter("output.avi", fourcc, fps, (w, h))
            writer.write(final)
        else:
            if writer is not None:
                writer.release()
                writer = None

        # Keyboard controls
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('b'):
            background = capture_background(cap, num_frames=60)
            if background is None:
                print("Warning: background recapture failed; keeping previous background.")
        elif key == ord('r'):
            recording = not recording

    if writer is not None:
        writer.release()
    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    main()
