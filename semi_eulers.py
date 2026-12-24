import math


class SemiEulers():
    def __init__(self):
        self.max_thrust_rate = 85000
        self.time_lag = 0.075
        self.mass_flow_rate = 0
        self.max_thrust = 45000

    def phys(self, space_ship, data, dt, lunar):
        new_a = ((space_ship.velocity)**2)/(2*space_ship.altitude) *math.copysign(1, -space_ship.velocity)
        thrust_needed = min(((space_ship.curr_mass * lunar.gravity)+(space_ship.curr_mass*new_a)), self.max_thrust)
        data["thrust_needed"].append(thrust_needed)
        if space_ship.curr_mass <= space_ship.empty_mass:
            space_ship.thrust = 0
        else:
            dr = min((abs(thrust_needed-space_ship.thrust))/self.time_lag, (self.max_thrust_rate))
            space_ship.thrust = space_ship.thrust+(dr*dt*(math.copysign(1, (thrust_needed-space_ship.thrust))))
        self.mass_flow_rate = (space_ship.thrust/(space_ship.isp * 9.80665))
        space_ship.calc_acceleration(lunar.gravity)


    def semi_euler(self, space_ship, free_fall, dt, lunar):
        if free_fall:
            space_ship.update_flight_comp(dt, -lunar.gravity, 0)
            space_ship.altitude = max(space_ship.altitude, 0)
        else:
            space_ship.update_flight_comp( dt, space_ship.acceleration, self.mass_flow_rate)
