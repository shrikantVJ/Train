SETS = {}


def mat(f):
    SETS[f.__name__] = f; return f
