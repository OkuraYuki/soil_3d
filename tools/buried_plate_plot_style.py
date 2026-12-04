"""地中板モデルの図を日本語・SI単位で統一する。"""
import warnings
from matplotlib import font_manager
import matplotlib.pyplot as plt
FONT='Noto Sans CJK JP'
font_manager.findfont(font_manager.FontProperties(family=FONT),fallback_to_default=False)
plt.rcParams.update({'font.family':FONT,'font.size':10,'axes.unicode_minus':False})
warnings.filterwarnings('error',message='Glyph .* missing from current font')
CASE_LABELS={'none':'板なし','conductive':'高導電率板','resistive':'低導電率板'}
