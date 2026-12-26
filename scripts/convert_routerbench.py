"""Convert RouterBench's pickle to parquet without running arbitrary pickle code.

The pickle only needs the pandas/numpy reconstruction functions listed in ALLOWED
(checked statically with pickletools). Any other import makes loading fail.
"""
import os
import pickle
import sys

ALLOWED = {
    ("builtins", "slice"),
    ("numpy", "dtype"),
    ("numpy", "ndarray"),
    ("numpy.core.multiarray", "_reconstruct"),
    ("numpy.core.numeric", "_frombuffer"),
    ("pandas._libs.internals", "_unpickle_block"),
    ("pandas.core.frame", "DataFrame"),
    ("pandas.core.indexes.base", "Index"),
    ("pandas.core.indexes.base", "_new_Index"),
    ("pandas.core.indexes.range", "RangeIndex"),
    ("pandas.core.internals.managers", "BlockManager"),
}
# numpy 2 renamed numpy.core -> numpy._core; map the old names to the new ones.
RENAMES = {"numpy.core.multiarray": "numpy._core.multiarray", "numpy.core.numeric": "numpy._core.numeric"}


class SafeUnpickler(pickle.Unpickler):
    def find_class(self, module, name):
        if (module, name) not in ALLOWED:
            raise pickle.UnpicklingError(f"blocked import {module}.{name}")
        return super().find_class(RENAMES.get(module, module), name)


def main(src: str, dst: str) -> None:
    with open(src, "rb") as f:
        df = SafeUnpickler(f).load()
    df.columns = [str(c) for c in df.columns]
    for c in df.columns:  # parquet needs one type per column
        if df[c].dtype == object:
            df[c] = df[c].map(lambda v: v if v is None or isinstance(v, str) else str(v))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    df.to_parquet(dst, index=False)
    print(f"wrote {dst}: {len(df)} rows, {len(df.columns)} columns")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
