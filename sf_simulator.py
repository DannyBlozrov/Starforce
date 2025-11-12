import math
import random
from sf_succ_rates import enhancement_dict,recovered_star_force

def closest_10(ilv: int) -> int:
    """Returns the closest level to a multiple of 10 for cost calculation."""
    return ilv - ilv % 10

def calc_current_upgrade(curr_sf: int, item_level: int, reduced_meso: bool = False, safeguard: bool = False, mvp: str = None) -> int:
    """Calculates the meso cost for a single upgrade attempt."""
    safeguard_multiplier = 1
    mvp_multiplier = 1
    reduced_meso_multiplier = 1

    if reduced_meso:
        reduced_meso_multiplier = 0.7
        
    if mvp == "silver":
        mvp_multiplier = 0.97
    elif mvp == "gold":
        mvp_multiplier = 0.95
    elif mvp in ["diamond", "red", "black"]:
        mvp_multiplier = 0.90

    # Safeguard cost override (full price)
    if safeguard and curr_sf <= 17 and curr_sf >= 15:
        safeguard_multiplier = 3
        reduced_meso_multiplier = 1

    ilv_10 = closest_10(item_level)
    base_cost_scalar = 0

    if curr_sf < 10:
        base_cost_scalar = math.floor((ilv_10**3) * ((curr_sf + 1) / 2500) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf == 10:
        base_cost_scalar = math.floor((ilv_10**3) * ((11**(2.7)) / 40000) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf == 11:
        base_cost_scalar = math.floor((ilv_10**3) * ((12**(2.7)) / 22000) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf == 12:
        base_cost_scalar = math.floor((ilv_10**3) * ((13**(2.7)) / 15000) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf == 13:
        base_cost_scalar = math.floor((ilv_10**3) * ((14**(2.7)) / 11000) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf == 14:
        base_cost_scalar = math.floor((ilv_10**3) * ((15**(2.7)) / 7500) + 10)
        cost = 100 * base_cost_scalar * reduced_meso_multiplier * mvp_multiplier
    elif curr_sf > 14:
        # Applies safeguard_multiplier only for SF > 14 (as per original logic)
        base_cost_scalar = math.floor((ilv_10**3) * (((curr_sf + 1)**(2.7)) / 20000) + 10)
        cost = 100 * base_cost_scalar * safeguard_multiplier * reduced_meso_multiplier * mvp_multiplier
    else:
        cost = 0

    return math.floor(cost)

def flip_coin(success_rate: float, maintain_rate: float, boom_rate: float) -> str:
    """Returns "boom", "maintain", or "success" based on rates."""
    rand_number = random.random()
    
    # Success range
    if rand_number >= (1.0 - success_rate):
        return "success"
    
    # Boom range
    if rand_number <= boom_rate:
        return "boom"
    
    # Maintain range
    return "maintain"

def calculate_sf_after_boom(curr_sf: int) -> int:
    """Returns the star level after an item booms."""
    return recovered_star_force.get(curr_sf, 0)

def calc_starforce(start: int, end: int, item_level: int, mvp: str = None, num_trials: int = 1000, safeguard: bool = False, reduced_boom: bool = False, reduced_meso: bool = False, starcatch: bool = False) -> dict:
    """Runs the full Monte Carlo simulation."""
    total_money = 0
    total_booms = 0
    
    # Use lists to store results for median calculation (though only average is requested/returned)
    money_results = []
    boom_results = []
    
    max_money = 0
    min_money = math.inf
    max_booms = 0
    min_booms = math.inf
    
    for _ in range(num_trials):
        money_wasted: int = 0
        num_booms = 0
        curr_sf = start
        
        while curr_sf < end:
            if curr_sf not in enhancement_dict:
                break # Should not happen if start/end are valid

            # Copy rates to modify them for events
            succ_rate, maintain_rate, boom_rate = enhancement_dict[curr_sf]
            
            # Apply safeguard logic (converts boom to maintain)
            if safeguard and curr_sf <= 17 and curr_sf >= 15:
                maintain_rate += boom_rate
                boom_rate = 0.0
            
            # Apply reduced boom logic (Shining SF)
            if reduced_boom and curr_sf >= 15 and curr_sf <= 20:
                boom_reduction = boom_rate * 0.3
                maintain_rate += boom_reduction
                boom_rate = boom_rate * 0.7
            
            # Apply star catching logic
            if(starcatch):
                #change rates after everything
                x = succ_rate
                y=maintain_rate
                z=boom_rate
                new_succ = 1.05*x
                new_main = ((1-1.05*x)*y)/(1-x)
                new_boom = ((1-1.05*x)*z)/(1-x)
                succ_rate=new_succ
                maintain_rate=new_main
                boom_rate=new_boom
                
            # Recalculate cost for this attempt
            money_wasted += calc_current_upgrade(curr_sf, item_level, reduced_meso, safeguard, mvp)
            
            curr_flip = flip_coin(succ_rate, maintain_rate, boom_rate)

            if curr_flip == "boom":
                curr_sf = calculate_sf_after_boom(curr_sf)
                num_booms += 1
            elif curr_flip == "success":
                curr_sf += 1
            # else: maintain (star force remains the same)
        
        # Check if the simulation ended at or after the target
        if curr_sf >= end:
            total_money += money_wasted
            total_booms += num_booms
            
            money_results.append(money_wasted)
            boom_results.append(num_booms)
            
            max_money = max(max_money, money_wasted)
            min_money = min(min_money, money_wasted)
            max_booms = max(max_booms, num_booms)
            min_booms = min(min_booms, num_booms)

    res: dict = {}
    res["max_money"] = max_money
    res["min_money"] = min_money
    res["max_booms"] = max_booms
    res["min_booms"] = min_booms
    res["average money"] = total_money / num_trials if num_trials > 0 else 0
    res["average booms"] = total_booms / num_trials if num_trials > 0 else 0
    res["num trials"] = num_trials
    
    # You could also calculate median here if needed, but averages are requested.
    
    return res

if __name__ == '__main__':
    # Example usage for testing
    test_results = calc_starforce(0, 22, 200, "diamond", num_trials=1000, safeguard=True, reduced_boom=True, reduced_meso=True, starcatch=True)
    print("Test Run Results:", test_results)