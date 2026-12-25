from Spaceship import Space_ship
from semi_eulers import SemiEulers
from Lunar_Environment import Lunar_Environment
import math
import csv
import pandas as pd

class Sim:
    def __init__(self):
        self.space_ship = Space_ship()
        self.Eulers = SemiEulers()
        self.dt = 0.02
        self.lunar = Lunar_Environment()
        self.og_mass = 15065
        # self.max_thrust_rate = 85000
        # self.time_lag = 0.075
        self.data_collected = {"time":[0.0],
                               "thrust":[self.space_ship.thrust], 
                               "altitude":[self.space_ship.altitude],
                               "velocity":[self.space_ship.velocity],
                               "thrust_needed":[0]
                              }
        self.headers = ["Touchdown Speed", "max upward speed", "% Of time at max thrust or 0", "fuel used"]
        self.n = 0
        self.x = 0
    
        

    def simulation(self):

        while self.space_ship.altitude > 0:
            #gonna use V^2= Vo^2 + 2achange in x

            ## Physics Logic
            # new_a = ((self.space_ship.velocity)**2)/(2*self.space_ship.altitude) *math.copysign(1, -self.space_ship.velocity)
            # thrust_needed = ((self.space_ship.curr_mass * self.lunar.gravity)+(self.space_ship.curr_mass*new_a))
            # self.data_collected["thrust_needed"].append(thrust_needed)
            # dr = min((abs(thrust_needed-self.space_ship.thrust))/self.time_lag, (self.max_thrust_rate))
            # self.space_ship.thrust = self.space_ship.thrust+(dr*self.dt*(math.copysign(1, (thrust_needed-self.space_ship.thrust))))
            # self.data_collected["thrust"].append(self.space_ship.thrust)
            # mass_flow_rate = (self.space_ship.thrust/(self.space_ship.isp * 9.80665))
            # self.space_ship.calc_acceleration(self.lunar.gravity)
            self.Eulers.phys(self.space_ship, self.data_collected, self.dt, self.lunar)
            self.Eulers.semi_euler(self.space_ship, False, self.dt, self.lunar)


            ## Data collection
            new_time = self.data_collected["time"][-1]+self.dt
            self.data_collected["time"].append(new_time)
            self.data_collected["velocity"].append(self.space_ship.velocity)
            self.data_collected["altitude"].append(self.space_ship.altitude)
            self.data_collected["thrust"].append(self.space_ship.thrust)

            #csv
            if self.space_ship.thrust == self.space_ship.max_thrust or self.space_ship.thrust == 0:
                self.x+=1
            
            if self.n%10 == 0:
                print(f"new spaceship thrust {self.space_ship.thrust}, new altitude {self.space_ship.altitude}, new velocity {self.space_ship.velocity}, new acceleration {self.space_ship.acceleration}, error_acc {self.Eulers.error_acc}")
            self.n+=1
            if self.space_ship.altitude < 1.7 and abs(self.space_ship.velocity)<1:
                self.free_fall()
                break
    
        impact_speed = math.sqrt((self.space_ship.velocity)**2 + (2*self.lunar.gravity*self.space_ship.altitude))
        if impact_speed < 3.05:
            new_time = self.data_collected["time"][-1]+self.dt
            self.data_collected["time"].append(new_time)
            self.data_collected["velocity"].append(0)
            self.data_collected["altitude"].append(0)
            self.data_collected["thrust"].append(0)
            self.data_collected["thrust_needed"].append(0)

            #csv
            data = [impact_speed, max(self.data_collected["velocity"]), (self.x/self.n), (self.og_mass-self.space_ship.curr_mass)]
            with open("landing reports.csv", mode="a", newline = "") as file:
                writer = csv.writer(file)
                writer.writerow(data)

            #dedupping csv
            da = pd.read_csv('landing reports.csv')
            da_cleaned = da.drop_duplicates(keep = "first")
            da_cleaned.to_csv('landing reports.csv', index = False)

            print("succesfully landed")
            print(impact_speed)
            print(f"new spaceship thrust {self.space_ship.thrust}, new altitude {self.space_ship.altitude}, new velocity {self.space_ship.velocity}, new acceleration {self.space_ship.acceleration}")
        else:
            print("crashed")
        return self.data_collected

    def free_fall(self):
        self.space_ship.thrust = 0
        #uses the Xf = Xo+Vot -1/2gt^2 formula it has a 1/2 cuz integrating a triangle basically to find distance and the acceleration is constant so its a triangle so its 1/2 bh B = time H = velocity or gt
        # time = (self.space_ship.velocity+math.sqrt((self.space_ship.velocity)**2+(4*(self.lunar.gravity/2)*self.space_ship.altitude)))/self.lunar.gravity
        # i = time/self.dt
        # for x in i: better to use just a while loop
        while self.space_ship.altitude > 0:

            self.data_collected["thrust"].append(self.space_ship.thrust)
            self.Eulers.semi_euler(self.space_ship, True, self.dt, self.lunar)
            new_time = self.data_collected["time"][-1]+self.dt
            self.data_collected["time"].append(new_time)
            self.data_collected["velocity"].append(self.space_ship.velocity)
            self.data_collected["altitude"].append(self.space_ship.altitude)
            self.data_collected["thrust_needed"].append(0)


if __name__ == "__main__":
    guide = Sim()
    guide.simulation()
            
