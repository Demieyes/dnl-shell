"""Squawk's rope-swing pose for the entrance, from his filmed grab (free): character/swing.webp, the same canvas and size as his clips."""
import cv2, numpy as np, sys
from PIL import Image
sys.path.insert(0, 'games/captain-squawk/source/tools'); from make_parrot_symbol import key
cap = cv2.VideoCapture('games/captain-squawk/source/character/grab-magenta.mp4'); cap.set(1, int(sys.argv[1]) if len(sys.argv) > 1 else 42); f = cap.read()[1]
p = cv2.resize(key(f), (900, 1600), interpolation=cv2.INTER_AREA); w, h = 792, 1408; s = cv2.resize(p, (w, h), interpolation=cv2.INTER_AREA)
o = np.zeros((1600, 900, 4), np.uint8); o[192:, 54:846] = s; Image.fromarray(o).save('games/captain-squawk/assets/character/swing.webp', quality=88, method=6)
