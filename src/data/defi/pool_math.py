"""Fee-free constant-product pool comparison and realized holding return."""
import math


def impermanent_loss(relative_price: float) -> float:
    """Equal-value constant-product pool versus holding, excluding fees."""
    if not math.isfinite(relative_price) or relative_price <= 0:
        raise ValueError('positive finite relative price required')
    root = math.sqrt(relative_price)
    return 2 / (root + 1 / root) - 1


def holding_return(initial_value: float, terminal_value: float, rewards: float, costs: float) -> float:
    if not all(math.isfinite(v) for v in (initial_value, terminal_value, rewards, costs)) or initial_value <= 0 or min(terminal_value, rewards, costs) < 0:
        raise ValueError('invalid holding values')
    return (terminal_value + rewards - costs) / initial_value - 1
