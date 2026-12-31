"""Observed chain costs and ABI review hints, not exploit probabilities."""
from collections.abc import Iterable, Mapping


def execution_fee(gas_used: int, effective_gas_price: int) -> int:
    """Execution fee in native atomic units; excludes separate L1/blob fees."""
    if any(type(v) is not int or v < 0 for v in (gas_used, effective_gas_price)):
        raise ValueError('nonnegative integer gas values required')
    return gas_used * effective_gas_price


def abi_review_hints(entries: Iterable[Mapping[str, object]]) -> tuple[str, ...]:
    """Flag mutable named functions for review, without inferring privileges."""
    names = {'mint', 'pause', 'blacklist', 'setfee', 'settax', 'transferownership', 'upgradeto'}
    return tuple(sorted({str(e['name']) for e in entries
                         if e.get('type') == 'function'
                         and isinstance(e.get('name'), str)
                         and str(e['name']).lower() in names
                         and e.get('stateMutability') in ('payable', 'nonpayable')}))
