"""
Watch a pull in physical time
=============================

The animation represents a symmetric draw at a constant stage separation speed. Playback duration on screen is illustrative.
"""

from FiberFusing import Pull

draw = Pull(heating_length=4e-3, stretching_length=12e-3, alpha=0.15)
speed = 2e-4
print("Pull duration (s)", draw.stretching_length/speed)

# %%
draw.plot_pull(speed=speed, initial_radius=62.5e-6, count=31)
