# Physics Behind the Lander
So this is basically all the math behind the simulator. For the rocket stuff (sections 1–4) I followed the derivations from NASA Glenn Research Center's [Guide to Rockets](https://www1.grc.nasa.gov/beginners-guide-to-aeronautics/guide-to-rockets/), I didn't come up with these myself, but I went through all of them by hand so I actually get where everything comes from instead of just plugging in formulas. My notes are scanned in each section. Sections 5–9 are the parts I had to figure out for my own simulation.

## 1. Thrust

  So force is F = ma, which is also F = m(dv/dt), which is also $F = \frac{dp}{dt}$ where p is momentum. For a rocket the momentum is coming from all the mass shooting out the nozzle, so that's where the first part of the thrust equation comes from. The second part comes from pressure, since P = F/A you just do some algebra and get F = PA, and that's where the pressure term comes from:

  $$F = \dot m V_e + A_e(P_e - P_0)$$

  - $\dot m$ = mass flow rate, basically how much exhaust mass leaves every second
  - $V_e$ = exhaust velocity
  - $A_e$ = area of the nozzle exit
  - $P_e$ = pressure of the exhaust, $P_0$ = surrounding pressure

  On the Moon there's pretty much no atmosphere so $P_0 = 0$, which makes it simpler.

  <img width="500" alt="03_thrust" src="https://github.com/user-attachments/assets/284bf2b1-c83c-4325-b4c4-5a249a6c0f44" />

## 2. Mass flow rate

  This one comes from conservation of mass, the rate mass goes into a spot has to be the same rate it leaves, so the mass flow rate stays constant:

  $$\dot m = \rho A V$$

  $\rho$ is the density, $A$ is the area and $V$ is the velocity.

## 3. Specific impulse

  You can kinda fold the pressure part into one "equivalent" exhaust velocity:

  $$V_{eq} = V_e + \frac{A_e(P_e - P_0)}{\dot m}$$

  which makes thrust just $F = \dot m V_{eq}$. Then specific impulse is just that velocity divided by Earth's gravity:

  $$I_{sp} = \frac{V_{eq}}{g_0}$$

  I use $g_0 = 9.80665\ \text{m/s}^2$ even though the lander is on the Moon, because Isp was defined using Earth's gravity, not the Moon's.

  **This is the formula my code actually uses:**

  $$F = I_{sp}\, g_0\, \dot m \qquad\Longleftrightarrow\qquad \dot m = \frac{F}{I_{sp}\, g_0}$$

  So the guidance figures out how much thrust it needs, and then this tells me how fast the fuel has to burn to get that thrust. I used Isp = 311 s which is Apollo's descent engine.

  <img width="500" alt="04_mass_flow_and_specific_impulse" src="https://github.com/user-attachments/assets/f86f8c59-e8b2-46bb-9763-58f7a1491142" />

## 4. Ideal rocket equation (background)

  If you do conservation of momentum on the rocket and the exhaust you end up with:

  $$\Delta u = V_{eq}\ln\left(\frac{m_0}{m_f}\right)$$

  and if gravity is pulling on it during a burn that lasts $t_b$:

  $$\Delta u = V_{eq}\ln\left(\frac{m_0}{m_f}\right) - g\,t_b$$

  My simulation doesn't actually use this equation since it just steps through time, but this is basically the reason the changing mass matters so much.

  <img width="500" alt="01_ideal_rocket_equation" src="https://github.com/user-attachments/assets/bca87164-4f59-4a58-b3b2-bc727296b6da" />
  <img width="500" alt="02_ideal_rocket_equation_continued" src="https://github.com/user-attachments/assets/9ea4a9e9-57fa-4860-8556-e087e41504b4" />

## 5. Guidance law (first version)

  This is how the lander worked before I added the PID controller. The code doesn't use it anymore, but the PID target in section 6 comes from the same equation.

  The whole idea was to get the lander to slow down so it hits the ground at basically 0 velocity. So I used the kinematics equation:

  $$v_f^2 = v^2 + 2a\,\Delta x$$

  The final velocity is 0, and since the lander is going down by its altitude h, $\Delta x = -h$. So:

  $$0 = v^2 - 2ah \quad\Longrightarrow\quad a = \frac{v^2}{2h}$$

  The negative from $\Delta x$ cancels out so a comes out positive, which is just an upward deceleration. Then I used Newton's second law to get the thrust (up is positive):

  $$F_{thrust} - mg = ma \quad\Longrightarrow\quad F_{thrust} = m(g + a)$$

  The guidance recalculated this every single step with whatever the current velocity, altitude and mass were.

  <img width="500" alt="05_guidance_logic" src="https://github.com/user-attachments/assets/5dbbb9da-3ba0-4269-8d6c-24f03ac7c695" />
  <img width="500" alt="06_guidance_idea_and_parameters" src="https://github.com/user-attachments/assets/b8537d6d-ed59-42df-a1ca-dd5480360e01" />

## 6. PID controller

  A PID controller looks at the gap between where you want to be (the setpoint) and where you actually are, and uses that error to decide the output. Here the output is thrust.

  **Target velocity.** The target can't be one number because it has to change with altitude. So I used the same kinematics equation as section 5, but this time I picked the deceleration ($a = 0.1\ \text{m/s}^2$) and solved for the velocity the lander should have at height h:

  $$0 = v^2 - 2ah \quad\Longrightarrow\quad v_{target} = -\sqrt{2ah}$$

  It's negative because the lander is going down. As h goes to 0 the target goes to 0 too, which is exactly what I want at the ground.

  **Error.**

  $$e = v_{target} - v$$

  Getting the signs right was the confusing part, so I checked the cases:

  | Case | Example | Error | What the engine does |
  |---|---|---|---|
  | Falling too fast | target -3, actual -10 | +7 | more thrust |
  | Falling too slow | target -10, actual -3 | -7 | less thrust |
  | Going up | target -10, actual +3 | -13 | less thrust |

  **P (proportional)** reacts to the error right now. I multiply by max thrust so the gain is basically a fraction of full throttle, and add the lander's weight so it's already hovering before it corrects anything:

  $$F_P = K_p\, e\, F_{max} + mg$$

  **I (integral)** adds up all the past error:

  $$F_I = \sum K_i\, e\, F_{max}\, \Delta t$$

  P by itself always leaves a gap. To slow down at 0.1 m/s² the thrust has to be more than the weight, but P only gives extra thrust if there's some error left. Once it settles:

  $$K_p\, e\, F_{max} = ma \quad\Longrightarrow\quad e = \frac{ma}{K_p F_{max}} \approx \frac{(7850)(0.1)}{(0.1)(45000)} \approx 0.17\ \text{m/s}$$

  Running the sim with only P gives about 0.19 m/s, which is close. With I added it drops to under 0.001 m/s. I also stop adding to the sum whenever P + I is already past 0 or max thrust, because the engine can't do any more and the extra buildup would just have to be undone later (this is called integral windup).

  **D (derivative)** reacts to how fast the error is changing:

  $$F_D = K_d\, \frac{e_n - e_{n-1}}{\Delta t}\, F_{max}$$

  **Total**, kept between 0 and max thrust:

  $$F = F_P + F_I + F_D, \qquad 0 \le F \le F_{max}$$

  The gains are $K_p = 0.1$, $K_i = 0.02$ and $K_d = 0.0001$. $K_d$ is so small that turning D off gives pretty much the same landing, so P and I are doing the work right now.

  <img width="500" alt="07_pid_overview" src="notes/07_pid_overview.jpg" />
  <img width="500" alt="08_pid_target_and_p_term" src="notes/08_pid_target_and_p_term.jpg" />

## 7. Euler's method

  Every time step ($\Delta t = 0.02$ s) the code just updates everything:

  $$m_{n+1} = m_n - \dot m\,\Delta t$$

  $$v_{n+1} = v_n + a_n\,\Delta t$$

  $$h_{n+1} = h_n + v_{n+1}\,\Delta t$$

  The mass can't go below the lander's empty mass, cuz you can't burn fuel you don't have. Using the new velocity to update the altitude (instead of the old one) makes this the semi-implicit version of Euler's method.

## 8. Engine cutoff and free fall

  Once the lander is under 1.7 m and going slower than 1 m/s, I set the thrust to 0 and let it free fall with lunar gravity ($g = 1.625\ \text{m/s}^2$). The height while it's falling is:

  $$h(t) = h_0 + v_0 t - \tfrac12 g t^2$$

  If you set h = 0 and solve the quadratic you get how long it falls, and the speed it hits the ground at is:

  $$v_{impact} = \sqrt{v_0^2 + 2 g h_0}$$

  If $v_{impact} < 3.05$ m/s, which is what the lunar module's landing gear was designed for, it counts as a safe landing.

## 9. Checking the simulation

  Since the controller holds the deceleration at 0.1 m/s², the descent should line up with the constant acceleration solution. For the 213.4 m start the target velocity at the beginning is:

  $$v = -\sqrt{2(0.1)(213.4)} \approx -6.53\ \text{m/s}$$

  and when the engine cuts off at 1.7 m it's:

  $$v = -\sqrt{2(0.1)(1.7)} \approx -0.58\ \text{m/s}$$

  So the time under power, then the impact speed and time from the free fall, are:

  $$t_{burn} = \frac{6.53 - 0.58}{0.1} \approx 59.5\ \text{s}$$

  $$v_{impact} = \sqrt{0.58^2 + 2(1.625)(1.7)} \approx 2.42\ \text{m/s}, \qquad t_{fall} = \frac{2.42 - 0.58}{1.625} \approx 1.1\ \text{s}$$

  | | By hand | Simulation |
  |---|---|---|
  | Total time | 60.6 s | 60.6 s |
  | Impact speed | 2.42 m/s | 2.43 m/s |

  This was honestly super useful cuz the code spits out a ton of numbers and there's no way I'm checking every step by hand.

  I did the same kind of check on the planned crashes. The deceleration needed to stop in time is $v^2/2h$, and the most the engine can give is $F_{max}/m - g$:

  | Start | Needed | Max available |
  |---|---|---|
  | 213.4 m, -45 m/s, 7,850 kg | 4.74 m/s² | 4.11 m/s² |
  | 121.9 m, -35 m/s, 7,750 kg | 5.02 m/s² | 4.18 m/s² |
  | 30.5 m, -18 m/s, 7,500 kg | 5.31 m/s² | 4.38 m/s² |
  | 213.4 m, -25 m/s, 15,065 kg | 1.46 m/s² | 1.36 m/s² |
  | 2172.9 m, -140 m/s, 8,600 kg | 4.51 m/s² | 3.61 m/s² |

  All five need more than the engine has at its starting mass, so they should crash, and they do. The sixth one starts with only 86 kg of fuel and runs out.

## Parameters

| Parameter | Value |
|---|---|
| Lunar gravity | 1.625 m/s² |
| Earth gravity ($g_0$) | 9.80665 m/s² |
| Specific impulse | 311 s |
| Empty mass | 4,214 kg |
| Max thrust | 45,000 N |
| Max thrust rate | 85,000 N/s |
| Engine lag time constant | 0.075 s |
| Target deceleration | 0.1 m/s² |
| $K_p$, $K_i$, $K_d$ | 0.1, 0.02, 0.0001 |
| Surrounding pressure | 0 |
| Time step | 0.02 s |
| Starting altitude | 9.1 m to 2,290.6 m |
| Starting velocity | -0.2 m/s to -140 m/s |
| Starting mass | 4,300 kg to 15,065 kg |
