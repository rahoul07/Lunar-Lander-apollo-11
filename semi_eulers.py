import math
from engine import engine

class SemiEulers():
    def __init__(self):
        self.mass_flow_rate = 0
        self.eng = engine()
        self.tune = 0.1
        self.kd = 0.0001
        self.int = 0.02
        self.acceleration = 0.1
        self.error_acc = 0
        self.prev_error = 0
        self.curr_error = 0

    def P_part(self, space_ship, lunar):
        self.curr_error = (-math.sqrt(2*self.acceleration*space_ship.altitude))-space_ship.velocity
        prop_thrust = (self.tune*self.curr_error*space_ship.max_thrust)+(space_ship.curr_mass*lunar.gravity)
        return prop_thrust

    def I_part(self, space_ship, dt, prop_thrust, error):
        new_total = (self.int*error*space_ship.max_thrust*dt)+self.error_acc
        if (prop_thrust+new_total) >= space_ship.max_thrust or (prop_thrust+new_total) <=0:
            self.error_acc += 0
        else:
            self.error_acc = new_total

    def D_part(self, space_ship, dt, error):
        if self.prev_error != 0:
            der_con = self.kd*((error-self.prev_error)/dt)*space_ship.max_thrust
        else:
            der_con = 0
        self.prev_error = error
        return der_con


    # def PID_system(self, space_ship, data, dt, lunar):
    #     # P part of the code
    #     error = (-math.sqrt(2*self.acceleration*space_ship.altitude))-space_ship.velocity
    #     prop_thrust = (self.tune*error*space_ship.max_thrust)+(space_ship.curr_mass*lunar.gravity)
        
    #     # I part of the code
    #     new_total = (self.int*error*space_ship.max_thrust*dt)+self.error_acc
    #     if (prop_thrust+new_total) >= space_ship.max_thrust or (prop_thrust+new_total) <=0:
    #         self.error_acc += 0
    #     else:
    #         self.error_acc = new_total
       
    #     # D part of the code
    #     if self.prev_error != 0:
    #         der_con = self.kd*((error-self.prev_error)/dt)*space_ship.max_thrust
    #     else:
    #         der_con = 0
    #     thrust_needed = max(0, min(prop_thrust +self.error_acc+der_con, space_ship.max_thrust))

    #     self.prev_error = error

    #     data["thrust_needed"].append(thrust_needed)

    #     return thrust_needed

    def phys(self, space_ship, data, dt, lunar):
        # new_a = ((space_ship.velocity)**2)/(2*space_ship.altitude) *math.copysign(1, -space_ship.velocity)
        # thrust_needed = min(((space_ship.curr_mass * lunar.gravity)+(space_ship.curr_mass*new_a)), self.max_thrust)
        # data["thrust_needed"].append(thrust_needed)
        prop_thrust = self.P_part(space_ship, lunar)
        self.I_part(space_ship, dt, prop_thrust, self.curr_error)
        der_con = self.D_part(space_ship, dt, self.curr_error)

        thrust_needed = max(0, min(prop_thrust +self.error_acc+der_con, space_ship.max_thrust))

        data["thrust_needed"].append(thrust_needed)
        data["P"].append(max(0, min(prop_thrust, space_ship.max_thrust)))
        data["PI"].append(max(0, min(prop_thrust+self.error_acc, space_ship.max_thrust)))       
        
        if space_ship.curr_mass <= space_ship.empty_mass:
            space_ship.thrust = 0
        else:
            self.eng.get_thrust(thrust_needed, space_ship, dt)
        self.mass_flow_rate = (space_ship.thrust/(space_ship.isp * 9.80665))
        space_ship.calc_acceleration(lunar.gravity)


    def semi_euler(self, space_ship, free_fall, dt, lunar):
        if free_fall:
            space_ship.update_flight_comp(dt, -lunar.gravity, 0)
            space_ship.altitude = max(space_ship.altitude, 0)
        else:
            space_ship.update_flight_comp( dt, space_ship.acceleration, self.mass_flow_rate)
