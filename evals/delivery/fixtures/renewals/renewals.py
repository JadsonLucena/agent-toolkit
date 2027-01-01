def count(events):
    return len({renewal_id for renewal_id, day in events})
