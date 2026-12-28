import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from simulation import Sim
import numpy as np

class Animation:
    system = Sim(0,0,0)
    data = system.run_all_sim()
    run = 0   # change this to animate a different run

    # the main plot
    fig, ax = plt.subplots(figsize=(5, 8))
    top = data[run]["altitude"][0] * 1.15
    ax.set_xlim(0, 100)
    ax.set_ylim(0, top)
    ax.set_ylabel("Altitude (m)")
    fig.subplots_adjust(left=0.18)

    #adding a thrust over time graph
    f, a = plt.subplots()
    a.plot(data[run]["time"][1:], data[run]["thrust"][1:], label = "Thrust over Time")
    a.plot(data[run]["time"][1:], data[run]["thrust_needed"][1:], label = "Thrust Needed over Time")
    a.plot(data[run]["time"][1:], data[run]["P"][1:], label = "Proportional Thrust Needed")
    a.plot(data[run]["time"][1:], data[run]["PI"][1:], label = "Proportional Integral Thrust Needed")
    a.legend()
    a.set_ylim(0, max(data[run]["thrust"]) * 1.05)
    a.set_xlabel("Time (s)")
    a.set_ylabel("Thrust (N)")
    a.set_title("Thrust over Time")
    a.grid(True)

    #adding a velocity over time
    fa, an = plt.subplots()
    an.plot(data[run]["time"][1:], data[run]["velocity"][1:])
    an.set_xlabel("Time (s)")
    an.set_ylabel("Velocity (m/s)")
    an.set_title("Velocity over Time")
    an.grid(True)

    # drawing the landing module using the png
    lander_img = plt.imread("lunar_module.png")

    #cropping the see through border so the legs sit right on the ground
    alpha = lander_img[:, :, 3]
    rows = np.where(alpha.max(axis=1) > 0)[0]
    cols = np.where(alpha.max(axis=0) > 0)[0]
    lander_img = lander_img[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
    img_h, img_w = lander_img.shape[:2]

    #scaling lander so it keeps its shape at any altitude
    box = ax.get_window_extent()
    lander_h = 0.072 * top
    lander_w = lander_h * (img_w / img_h) * (100 / box.width) * (box.height / top)
    lander_box = np.array([50 - lander_w / 2, 50 + lander_w / 2, 0, lander_h])

    #aspect auto so the image doesnt mess up the axes
    apollo_11 = ax.imshow(lander_img, extent = lander_box, aspect = "auto", zorder = 2)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, top)
    ax.set_facecolor("Black")

    #updating frame req for function animation call
    def update(frame, shape, box, altitude):
        shape.set_extent(box + np.array([0, 0, altitude[frame], altitude[frame]]))
        return (shape,)

    #300 frame lim
    steps = len(data[run]["altitude"])
    skip = max(5, steps // 300)
    frames = list(range(0, steps, skip)) + [steps - 1]

    #animating
    animate = FuncAnimation(fig, update, frames=frames, fargs=(apollo_11, lander_box, data[run]["altitude"]), interval=33, blit=True, repeat = False)
    animate.save("2dLander.gif", writer = "pillow", fps = 33)

    #thrust graph + velocity graph
    fa.savefig("velocity.png")
    f.savefig("thrust.png")
    plt.show()

simulate = Animation()