import matplotlib.pyplot as plt
import matplotlib.patches as patches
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

    # drawing the landing module, 12 wide by 9 tall
    Polygon_verticies = np.array([[44, 0], [56, 0], [54, 4], [54, 9], [46, 9], [46, 4]], dtype=float)

    #scaling lander so it keeps its shape at any altitude
    box = ax.get_window_extent()
    y_scale = 0.08 * top / 10
    x_scale = y_scale * (100 / box.width) * (box.height / top)
    Polygon_verticies[:, 0] = 50 + (Polygon_verticies[:, 0] - 50) * x_scale
    Polygon_verticies[:, 1] *= y_scale

    apollo_11 = patches.Polygon(Polygon_verticies, closed = True, facecolor = "blue", edgecolor = "black")
    ax.add_patch(apollo_11)

    #updating frame req for function animation call
    def update(frame, shape, verticies, altitude):
        shape.set_xy(verticies + np.array([0, altitude[frame]]))
        return (shape,)

    #300 frame lim
    steps = len(data[run]["altitude"])
    skip = max(5, steps // 300)
    frames = list(range(0, steps, skip)) + [steps - 1]

    #animating
    animate = FuncAnimation(fig, update, frames=frames, fargs=(apollo_11, Polygon_verticies, data[run]["altitude"]), interval=33, blit=True, repeat = False)
    animate.save("2dLander.gif", writer = "pillow", fps = 33)

    #thrust graph + velocity graph
    fa.savefig("velocity.png")
    f.savefig("thrust.png")
    plt.show()

simulate = Animation()