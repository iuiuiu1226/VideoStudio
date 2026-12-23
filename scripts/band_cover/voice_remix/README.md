# Clearer voice for a loud rehearsal recording

Used on メガネを外して from 31 s, where the drums covered the singer. Before 31 s the band is untouched and only the
quieter sung lines are lifted, by 5 dB at most.

The drums are lowered by one fixed amount. Do not level them: the band wants the drummer's own loud and soft playing kept.

1. Convert the recordings to 44.1 kHz stereo WAV: `mix44.wav` (rehearsal take) and `far44.wav` (live take).
2. `separate_voice.py MODEL mix44.wav voc_rof 0 K` for K = 0, 1, 2 ... until it exits with 3, then
   `join_voice.py mix44.wav voc_rof 0`. One 8 s chunk per process, because the model needs a lot of memory.
3. `separate_drums.py MODEL K` for every K, then `join_drums.py`: writes `drums.wav`, `bass.wav`, `other.wav`, `nodrums44.wav`.
4. Run step 2 again on `nodrums44.wav` (folder `voc_nd`, start 28) and on `far44.wav` (folder `voc_far`, start 26.5).
   Taking the drums out first recovers more of the voice in the loud parts.
5. `remix.py mix.wav -8 -17 .8 2.5 .6` with the subtitle file copied to `subs.ass`.
6. Final level (-13.8 LUFS, peaks at -1.5 dBTP), used as the `mix` source of `megane_full_plan_v10.json`:
   `ffmpeg -i mix.wav -af "volume=0.18dB,aresample=192000,alimiter=limit=0.84:attack=2:release=60:level=false,aresample=48000" -c:a pcm_s24le mix48.wav`

Create the output folders (`voc_rof`, `voc_nd`, `voc_far`, `dr`) first.
Twelve lines (36.1, 38.0, 44.8, 47.5, 49.8, 53.5, 61.8, 64.8, 68.0, 76.8, 88.6 and 91.1 s) lose words under the drums
in the rehearsal take, so the whole line uses the voice of the live take. Both takes match in melody and are within
0.05 s of each other.

The voice is levelled with a fader ride in two passes (0.8 of the way on syllables, then 0.6 on phrases), because one
gain per line left it jumping between loud and soft. Loudness of 1 s phrases now varies by 2.4 dB instead of 9.2 dB.
The band (not the drums) comes up 2.5 dB while the singer breathes.

Models (ONNX, MIT licence, from Hugging Face, not in this repo):
`smank/mel-band-roformer-vocals-onnx` for the voice and `smank/htdemucs-onnx` (`htdemucs_ft.onnx`) for the drums.
