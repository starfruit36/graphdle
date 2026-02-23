import os
import random
import math
from fractions import Fraction

WIDTH = 60
HEIGHT = 25
X_RANGE = (-10, 10)
Y_RANGE = (-10, 10)

FAMILIES = ["Linear", "Quadratic", "Absolute", "Sine"]
class Graphdle:
    def __init__(self):
        self.current_family = ""
        self.params = {}  # Dict to store {a: 1, b: 0, c: -2} etc.
        
    def generate_problem(self):
        """
        1. Randomly pick a family from FAMILIES.
        2. Based on the family, generate random integer coefficients.
           - Linear: y = mx + b (params: m, b)
           - Quadratic: y = ax^2 + bx + c
           - Absolute: y = a|x+h| + k (params: a, h, k)
           - Sine: y = a*sin(b*x+c) (params: a, b, c)
        """
        self.current_family = random.choice(FAMILIES)

        def rand_float(allow_zero=True):
            while True:
                # 1 decimal place keeps it playable
                val = round(random.uniform(-5.0, 5.0), 1)
                if allow_zero or val != 0.0:
                    return val

        if self.current_family == "Linear":
            self.params = {"m": rand_float(False), "b": rand_float()}
        elif self.current_family == "Quadratic":
            self.params = {"a": rand_float(False), "b": rand_float(), "c": rand_float()}
        elif self.current_family == "Absolute":
            self.params = {"a": rand_float(False), "h": rand_float(), "k": rand_float()}
        else:  # Sine
            # Pick clean phase number
            x_val = random.randint(-12, 12)
            self.params = {
                "a": rand_float(False),
                "b": rand_float(False),
                "c": (x_val / 12) * math.pi,
                "c_num": x_val  # The clean integer to check the user's guess against
            }
            
    def solve_y(self, x, family, params):
        if family == "Linear":
            return params['m'] * x  + params['b']
        elif family == "Quadratic":
            return (params['a'] * x**2) + (params['b'] * x) + params['c']
        elif family == "Absolute":
            return params['a'] * abs(x + params['h']) + params['k']
        elif family == "Sine":
            return params['a'] * math.sin(params['b'] * x + params["c"])
        return x

    def render(self):
        # Configuration for visual scaling
        screen_h = 21  
        screen_w = 61 
        
        grid = [[' ' for _ in range(screen_w)] for _ in range(screen_h)]

        # Draw Axes
        center_y = screen_h // 2
        center_x = screen_w // 2

        for x in range(screen_w):
            grid[center_y][x] = '-'

        for y in range(screen_h):
            grid[y][center_x] = '|'

        # Center Origin
        grid[center_y][center_x] = '+'

        # Scan every column (x-pixel) on the screen
        for col in range(screen_w):
            # Screen X
            math_x = X_RANGE[0] + (col / (screen_w - 1)) * (X_RANGE[1] - X_RANGE[0])
            
            # Calculate Math Y
            math_y = self.solve_y(math_x, self.current_family, self.params)

            # Screen Y
            if Y_RANGE[0] <= math_y <= Y_RANGE[1]:
                ratio_y = (math_y - Y_RANGE[0]) / (Y_RANGE[1] - Y_RANGE[0])
                screen_y = int((1.0 - ratio_y) * (screen_h - 1))

                # Plot
                if 0 <= screen_y < screen_h:
                    if grid[screen_y][col] == '-' or grid[screen_y][col] == '|':
                        grid[screen_y][col] = '#'  # Intersection
                    else:
                        grid[screen_y][col] = '*'

        # Print with Labels
        print("\n")
        for row_idx, row_chars in enumerate(grid):
            current_y_val = Y_RANGE[1] - (row_idx / (screen_h - 1)) * (Y_RANGE[1] - Y_RANGE[0])

            if row_idx % 5 == 0 or row_idx == screen_h - 1:
                label = f"{int(current_y_val):3d}| "
            else:
                label = "   | "  # Empty padding

            print(label + "".join(row_chars))
        print("    " + f"{X_RANGE[0]}".ljust(center_x) + "0".center(1) + f"{X_RANGE[1]}".rjust(center_x))
        print("\n")

    def get_user_guess(self):
        """
        If Quadratic, ask for a, h, k.
        Returns a dict of guesses.
        """
        print(f"Guess the params for {self.current_family}:")
        try:
            if self.current_family == "Linear":
                return {"m": float(input("Enter slope: ")), "b": float(input("Enter intercept: "))}
            elif self.current_family == "Quadratic":
                return {
                    "a": float(input("Enter coefficient for x^2 term: ")), 
                    "b": float(input("Enter coefficient for x term: ")), 
                    "c": float(input("Enter constant: "))
                }
            elif self.current_family == "Absolute":
                return {
                    "a": float(input("Enter slope: ")), 
                    "h": float(input("Enter absolute constant: ")), 
                    "k": float(input("Enter intercept: "))
                }
            else:
                return {
                    "a": float(input("Enter magnitude: ")), 
                    "b": float(input("Enter frequency: ")), 
                    "c_num": float(input("Enter phase numerator (c in c/12 π): "))
                }
        except ValueError:
            print("[ERROR] Enter numbers only (e.g., -1.5).")
            return None

    def calculate_point(self):
        def fmt(val):
            """
            Returns a float if it's clean (e.g., 1.5), otherwise a fraction (e.g., -1/3).
            """
            frac = Fraction(val).limit_denominator(100)
            # If the denominator cleanly divides into 100, it's a nice short decimal
            if frac.denominator in (1, 2, 4, 5, 10, 20, 25, 50):
                # Return as a clean float, stripping trailing zeros
                return f"{val:.2f}".rstrip('0').rstrip('.') if val % 1 == 0 else str(round(val, 2))
            # Otherwise, give the exact fraction
            return f"{frac.numerator}/{frac.denominator}"

        data = {}
        p = self.params

        if self.current_family == "Linear":
            y_int = p['b']
            x_int = -y_int / p['m']
            data = {"X intercept": f"({fmt(x_int)}, 0)", "Y intercept": f"(0, {fmt(y_int)})"}

        elif self.current_family == "Quadratic":
            a, b, c = p['a'], p['b'], p['c']
            extrema = -b / (2 * a)
            delta = b ** 2 - 4 * a * c
            extreme_point = c - (b ** 2 / (4 * a))

            if delta <= 0:
                data = {
                    "Extrema": f"({fmt(extrema)}, {fmt(extreme_point)})",
                    "x_1": f"(1, {fmt(a + b + c)})",
                    "x_-1": f"(-1, {fmt(a - b + c)})"
                }
            else:
                data = {
                    "Extrema": f"({fmt(extrema)}, {fmt(extreme_point)})",
                    "Root 1": f"({fmt((-b - math.sqrt(delta)) / (2 * a))}, 0)",
                    "Root 2": f"({fmt((-b + math.sqrt(delta)) / (2 * a))}, 0)"
                }

        elif self.current_family == "Absolute":
            a, h, k = p['a'], p['h'], p['k']
            y_int = abs(h) * a + k
            data = {"Extrema": f"({fmt(-h)}, {fmt(k)})", "Y intercept": f"(0, {fmt(y_int)})"}

        elif self.current_family == "Sine":
            a, b, c = p['a'], p['b'], p['c']
            first_spike = ((math.pi / 2) - c) / b
            # Factor out pi
            pi_coeff_str = fmt(first_spike / math.pi)
            # Clean up the formatting 
            if pi_coeff_str == "1":
                spike_x = "π"
            elif pi_coeff_str == "-1":
                spike_x = "-π"
            elif pi_coeff_str == "0":
                spike_x = "0"
            else:
                spike_x = f"{pi_coeff_str}π"
            phase_y = a * math.sin(c)
            data = {"First spike": f"({spike_x}, {fmt(a)})", "Y intercept": f"(0, {fmt(phase_y)})"}
        return data

    def print_hud(self):
        point = self.calculate_point()
        if not point:
            return
        print("\n" + "-" * 60)
        print(" [ DATA POINT ] ".center(60, '='))
        for key, value in point.items():
            print(f" {key:<15}: {value}")
        print("-" * 60 + "\n")

    def check_guess(self, guess):
        """
        Universal float-safe win condition. 
        Iterates only through the keys the user guessed.
        """
        for key, user_val in guess.items():
            if self.current_family == "Sine" and key == "c":
                target_val = self.params.get("c_num")
            else:
                target_val = self.params.get(key)

            # abs_tol=1e-4 handles the 4.2000000001 != 4.2 float trap
            if not math.isclose(user_val, target_val, abs_tol=1e-4):
                return False

        return True

    def play(self):
        while True:
            self.generate_problem()
            playing_level = True
            stage = 1

            while playing_level:
                os.system('cls' if os.name == 'nt' else 'clear')
                print("=== TERMINAL GRAPHDLE ===")
                self.render()
                if stage == 1:
                    guess_fam = input("Identify the function family: ").strip().lower()
                    if guess_fam == self.current_family.lower():
                        stage = 2
                    else:
                        print("\n[WRONG] Look at the shape again.")
                        if input("Try again? (y/n): ").lower() != 'y':
                            playing_level = False
                elif stage == 2:
                    self.print_hud()
                    guess_params = self.get_user_guess()
                    if not guess_params:
                        continue
                    won = all(
                        math.isclose(guess_params[k], self.params.get(k, float('inf')), abs_tol=1e-5)
                        for k in guess_params
                    )

                    if won:
                        print("\n[CORRECT] You got one more in you?")
                        input("Press Enter for next graph...")
                        playing_level = False
                    else:
                        print(f"\n[WRONG] Git gud.")
                        if input("Try again? (y/n): ").lower() != 'y':
                            print(f"Correct was: {self.params}")
                            input("Press Enter to continue...")
                            playing_level = False
                            
if __name__ == "__main__":
    game = Graphdle()
    game.play()