# Nasolabial fold softening

Run before `build_poster_ending.sh`; feed it the `.mkv` this produces.

    pip install mediapipe opencv-python-headless numpy     # also needs libegl1 libgles2
    # models (put in one folder):
    #   https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task
    #   https://storage.googleapis.com/mediapipe-models/face_detector/blaze_face_full_range/float16/1/blaze_face_full_range.tflite
    python process_video.py scripts/retouch <models_dir> <input> <cut_seconds> <out.mkv>

Run one video at a time (two MediaPipe processes at once failed here).

Settings used:
- Video 2: `RETOUCH_KW='{"strength":0.6,"valley":0.14,"width":0.14,"max_lift":40,"ext_bot":0.6}'`
  (band reaches further below the mouth corners; strength 1.0 looked overdone)
- Video 1: defaults in `process_video.py`, made with the earlier `retouch.py`
  that had no thin-crease step; re-running it now gives a slightly stronger result

- `facelm.py`: full-range face detector, then FaceLandmarker on each face crop,
  so small faces in group shots are found too.
- `retouch.py`: inside a soft band along landmarks 203-206-216-212 /
  423-426-436-432, fills narrow dark creases (morphological closing on lightly
  blurred luminance), plus a thresholded step that fills the thin, sharp core of
  a deep crease (otherwise left as a pencil-like line), matches the lifted area
  to the surrounding skin colour,
  and protects lips, nostrils and non-skin pixels. It only brightens creases.
- `process_video.py`: tracks faces across frames, smooths landmarks over
  time, fades the effect in or out where a face enters or leaves, and writes a
  near-lossless intermediate with the original audio.
