"""Reject ambiguous objects and nonstandard constants at JSON boundaries."""

import json


def unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError
    return obj


def reject_constant(_):
    raise ValueError


def parse(raw):
    return json.loads(
        raw,
        object_pairs_hook=unique,
        parse_constant=reject_constant,
    )
