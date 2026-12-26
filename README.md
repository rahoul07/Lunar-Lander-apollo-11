# Lunar Lander Simulator (Apollo 11)
-![Lunar lander descent animation](2dLander.gif)


A physics based simulation that models the descent of Apollo 11's lunar module. A PID controller runs the throttle and brings the lander down from as high as 2290 meters (about 7,500 ft) to a safe landing. I worked through some of the derivations from the NASA site, plus the math for my controller, and it can all be seen in [PHYSICS.md](PHYSICS.md)

## What it does
  - Runs 22 different starting points in one go: 16 from Apollo 11's descent (2290 m down to 9 m) and 6 that are supposed to crash
  - Uses a PID controller to slow the lander down to a safe landing
  - Cuts the engine when altitude is less than 1.7 and the speed is safe to do so letting the craft free fall to simulate how apollo 11 landed their craft
  - Checks if each landing was safe and logs every run to `landing reports.csv`
  - Animates the landing and plots the thrust and velocity

## How it Works
  - Thrust was calculated in the spaceship.py using specific impulse(311) multiplies by earths gravity 9.80665 (because ISP was calculated on earths surface) multiplied by the mass flow rate.
  - Changing mass the main problem faced when solving how to land the craft is the changing mass of the rocket since the rocket kept getting lighter because the fuel kept flowing out it caused changes in the amount of thrust needed to maintain a safe descent
  - Semi-implicit Eulers method, updates the velocity first and then uses that new velocity to update the altitude, with a dt of 0.02
  - Max thrust is capped at 45,000 N, and once the fuel runs out the engine shuts off

## Guidance (PID Controller)
  The controller compares how fast the lander should be falling at its current altitude to how fast it's actually falling, and changes the throttle to close that gap.

  The target comes from the kinematic equation V^2 = V0^2 + 2aΔx. With a final velocity of 0 and a constant deceleration of 0.1 m/s², the target velocity is -sqrt(2 * 0.1 * altitude), so the lander is allowed to fall fast up high and has to slow down as it gets close to the ground.

  - P (Kp = 0.1): reacts to the current error. I also add the lander's weight (mass * gravity) here so the engine is already holding the lander up before it corrects anything
  - I (Ki = 0.02): adds up past error. With only P the lander was always about 0.19 m/s off the target, and I gets rid of that. It stops adding up when the throttle is already at 0 or max so it doesn't overshoot later
  - D (Kd = 0.0001): reacts to how fast the error is changing. The gain is really small so right now it barely changes the landing

  My first version solved a = v^2/2Δx every step and set the thrust straight from that. The derivations for both versions are in PHYSICS.md

## Engine Response (Lag and Rate Limiter)
  Before, the thrust would jump straight to whatever the guidance asked for in a single step, which a real engine can't do. Now the thrust moves toward the commanded value gradually using two limits:
  - Gradual lag: the engine behaves like a first order lag with a time constant of 0.075 s, so the rate of change is (thrust_needed - thrust) / 0.075. Big gaps close quickly and small gaps close slowly, so the thrust eases into the target instead of snapping to it.
  - Rate limiter: that rate is capped at a max of 85,000 N/s (`max_thrust_rate`), so even when the gap is huge (like at the start when the thrust is 0) the engine can't ramp up faster than that.

  Each step the thrust updates as thrust += min(|error| / 0.075, 85000) * dt * sign(error). This gets rid of the sudden thrust spike at the start and makes the thrust plot smooth.

## Engine Cutoff
  The real lunar module also cut off at altitude 1.7 meters to ensure the safety of the craft and land safely. These numbers were thing I copied and I also added a velocity check, so the engine only cuts off if the lander is going slower than 1 m/s, then the code runs a free fall system.

## Checking For Safety of the Lunar Lander
  I used a metric that if the lunar lander had fallen at a rate of greater than 3.05 m/s it would be considered a crash landing.

## Code Structure
  - Lunar_Environment.py - has the lunar gravity
  - Spaceship.py - contains the landers mass, engine values, flight values, and thrust/acceleration calculations
  - engine.py - thrust lag and rate limiter
  - semi_eulers.py - PID controller and the Euler step
  - simulation.py - runs all the starting points, free fall, safety check, and writes the CSV
  - animation.py - runs the simulation, then makes the gif and the plots

## How to install
  ```
  pip install numpy matplotlib pandas pillow
  python simulation.py   # runs every starting point and updates landing reports.csv
  python animation.py    # also makes the gif and the plots
  ```
  To animate a different starting point, change `run` at the top of animation.py

## Limitations
  - Doesnt contain horizontal motion
  - Engine lag and rate limit are simple approximations (first order lag + max rate), not a full model of the descent engine's throttle
  - Constant Lunar gravity (doesnt account for mascons)
  - The PID gains were tuned by hand
  - Lunar lander not drawn to scale in the animation

## Things to work on
  - Tune the D part so it actually does something
  - Add more plots
  - Look into horizontal motion as well
  - Add mascons
  - Experiment with different landing manuevers (suicide burn)

## Results
  | Starting points | Result | Touchdown speed |
  |---|---|---|
  | 16 from Apollo 11's descent | All landed | 2.43 to 2.47 m/s |
  | 6 planned crashes | All crashed | 8.7 to 62.7 m/s |

  The limit for a safe landing is 3.05 m/s. Five of the planned crashes come in too fast for the engine to stop in time even at max thrust, and the sixth runs out of fuel. Every run is in [landing reports.csv](landing%20reports.csv)

  These plots are for the highest start (2290.6 m, -44.2 m/s). The engine runs at max thrust for the first few seconds to catch up to the target velocity, then settles into a steady deceleration:

  -![Thrust over Time Plot](thrust.png)
  -![Velocity over Time Plot](velocity.png)

## Sources
  - Apollo 11 landing transcript: nasa.gov
  - Apollo Lunar Module landing gear report, W. F. Rogers, NASA: nasa.gov
  - Guide to Rockets, NASA Glenn Research Center: [grc.nasa.gov](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/guide-to-rockets/)
