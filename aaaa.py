# -*- coding: utf-8 -*-
"""
Created on Sat Jun 19 16:11:11 2021

@author: gguic
"""

# %matplotlib inline
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

img = Image.open(r"D:\Users\gguic\OneDrive\Área de Trabalho\Back up GUi\TCC\calibresultf.png")
img
plt.imshow(img)
plt.show()