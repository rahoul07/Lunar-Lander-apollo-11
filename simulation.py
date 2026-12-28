from Spaceship import Space_ship
from semi_eulers import SemiEulers
from Lunar_Environment import Lunar_Environment
import math
import csv
import pandas as pd

class Sim:
    def __init__(self, altitude, velocity, mass):
        self.space_ship = Space_ship(altitude, velocity, mass)
        self.Eulers = SemiEulers()
        self.dt = 0.02
        self.lunar = Lunar_Environment()
        self.og_mass = mass
        self.startingA = altitude
        self.startingV = velocity
        # self.max_thrust_rate = 85000
        # self.time_lag = 0.075
        # self.headers = ["Starting Altitude", "Starting Velocity", "Starting Mass", "Touchdown Speed", "max upward speed", "% Of time at max thrust","% Of time at 0 thrust", "fuel used", "results"]
        self.n = 0
        self.x = 0
        self.y = 0


    def run_all_sim(self):
        starts = [
                # Apollo 11 descent
                (2290.6, -44.2, 8600),   
                (2172.9, -38.1, 8600),   
                (228.6, -7.0, 7900),     
                (213.4, -6.4, 7850),     
                (182.9, -5.8, 7800),     
                (164.6, -4.6, 7800),     
                (156.1, -4.9, 7800),     
                (121.9, -2.7, 7750),     
                (106.7, -1.2, 7700),     
                (100.6, -2.0, 7700),     
                (91.4, -1.1, 7650),      
                (67.1, -1.1, 7550),      
                (30.5, -1.1, 7500),      
                (22.9, -0.2, 7450),      
                (12.2, -0.8, 7400),      
                (9.1, -0.8, 7350),       
        
                # Planned crashes
                (213.4, -45, 7850),      
                (121.9, -35, 7750),      
                (30.5, -18, 7500),       
                (213.4, -25, 15065),     
                (2172.9, -140, 8600),    
                (213.4, -6.4, 4300),     
            ]
        results = {}
        n = 0
        for alt, vel, mass in starts:
            sim =  Sim(alt, vel, mass)
            results[n] = sim.simulation()
            n += 1
        return results
        

    def simulation(self):

        data_collected = {"time":[0.0],
                                "thrust":[self.space_ship.thrust], 
                                "altitude":[self.space_ship.altitude],
                                "velocity":[self.space_ship.velocity],
                                "thrust_needed":[0],
                                "P":[0],
                                "PI":[0]
                                }


        while self.space_ship.altitude > 0:
            self.Eulers.phys(self.space_ship, data_collected, self.dt, self.lunar)
            self.Eulers.semi_euler(self.space_ship, False, self.dt, self.lunar)


            ## Data collection
            new_time = data_collected["time"][-1]+self.dt
            data_collected["time"].append(new_time)
            data_collected["velocity"].append(self.space_ship.velocity)
            data_collected["altitude"].append(self.space_ship.altitude)
            data_collected["thrust"].append(self.space_ship.thrust)

            #csv
            if self.space_ship.thrust >= (0.999*self.space_ship.max_thrust):
                self.x+=1

            if self.space_ship.thrust == 0:
                self.y += 1
            
            # if self.n%10 == 0:
            #     print(f"new spaceship thrust {self.space_ship.thrust}, new altitude {self.space_ship.altitude}, new velocity {self.space_ship.velocity}, new acceleration {self.space_ship.acceleration}, error_acc {self.Eulers.error_acc}")
            self.n+=1
            if self.space_ship.altitude < 1.7 and abs(self.space_ship.velocity)<1:
                self.free_fall(data_collected)
                break
    
        impact_speed = math.sqrt((self.space_ship.velocity)**2 + (2*self.lunar.gravity*self.space_ship.altitude))

        #csv
        data = [self.startingA, self.startingV, self.og_mass, impact_speed, max(0, max(data_collected["velocity"])), (self.x/self.n *100), (self.y/self.n*100), (self.og_mass-self.space_ship.curr_mass), "Land" if impact_speed<3.05 else "Crashed"]
        with open("landing reports.csv", mode="a", newline = "") as file:
            writer = csv.writer(file)
            writer.writerow(data)

        #dedupping csv
        da = pd.read_csv('landing reports.csv')
        da_cleaned = da.drop_duplicates(subset=["Starting Altitude", "Starting Velocity", "Starting Mass"], keep="last")
        da_cleaned.to_csv('landing reports.csv', index = False)

        if impact_speed < 3.05:
            new_time = data_collected["time"][-1]+self.dt
            data_collected["time"].append(new_time)
            data_collected["velocity"].append(0)
            data_collected["altitude"].append(0)
            data_collected["thrust"].append(0)
            data_collected["thrust_needed"].append(0)
            data_collected["P"].append(0)
            data_collected["PI"].append(0)

            # print("succesfully landed")
            # print(impact_speed)
            # print(f"new spaceship thrust {self.space_ship.thrust}, new altitude {self.space_ship.altitude}, new velocity {self.space_ship.velocity}, new acceleration {self.space_ship.acceleration}")
        return data_collected

    
    def free_fall(self, data):
        self.space_ship.thrust = 0
        #uses the Xf = Xo+Vot -1/2gt^2 formula it has a 1/2 cuz integrating a triangle basically to find distance and the acceleration is constant so its a triangle so its 1/2 bh B = time H = velocity or gt
        # time = (self.space_ship.velocity+math.sqrt((self.space_ship.velocity)**2+(4*(self.lunar.gravity/2)*self.space_ship.altitude)))/self.lunar.gravity
        # i = time/self.dt
        # for x in i: better to use just a while loop
        while self.space_ship.altitude > 0:

            data["thrust"].append(self.space_ship.thrust)
            self.Eulers.semi_euler(self.space_ship, True, self.dt, self.lunar)
            new_time = data["time"][-1]+self.dt
            data["time"].append(new_time)
            data["velocity"].append(self.space_ship.velocity)
            data["altitude"].append(self.space_ship.altitude)
            data["thrust_needed"].append(0)
            data["P"].append(0)
            data["PI"].append(0)


if __name__ == "__main__":
    guide = Sim(0,0,0)
    guide.run_all_sim()
            
