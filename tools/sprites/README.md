# Weather icon generator

`make_sprites.py` draws the 32x32 weather icons and the 9x9 wind arrows with Pillow and prints them as C arrays (XBM bit order) for `weather_clock.ino`. `make48.py` renders the same icons at 48x48 for the Weather only layout.

```
pip install pillow
python3 make_sprites.py preview     # ASCII preview of every 32x32 icon
python3 make_sprites.py c           # C arrays for the 32x32 icons
python3 make_sprites.py arrowsc     # C array for the 8 wind arrows
python3 make48.py preview           # ASCII preview of the 48x48 icons
python3 make48.py c                 # C arrays for the 48x48 icons
```

Paste the output over the matching arrays in the `LAYOUT BEGIN` block of the sketch.
