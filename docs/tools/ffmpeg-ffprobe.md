# ffmpeg + ffprobe — encode & verify tool

PIL er PNG frame sequence ke asol video banay ffmpeg, ar ffprobe diye size/duration verify hoy.

![ffmpeg + ffprobe — encode & verify tool animation](../../assets/animations/07-stats.gif)

*Example: `examples/animations/07-stats.json` theke render kora.*

## Kivabe kaj kore
- MP4: `ffmpeg -framerate FPS -i %05d.png -c:v libx264 -pix_fmt yuv420p out.mp4`
- GIF: same frames, `scale=540:960`.
- Verify: `ffprobe -show_entries stream=width,height` -> `1080,1920` na hole deliver na.
- System tool, pip package na. Missing hole approval niye OS package manager diye install.

Animation example: ring/bar/dots frames encode hoye GIF hoise.
