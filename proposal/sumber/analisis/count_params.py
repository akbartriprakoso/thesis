"""Count trainable parameters of EfficientNet-B0/B2 for FE, PFT (from block6a_expand_conv, BN frozen) and FFT.
Usage: python count_params.py   (needs TensorFlow; weights are not downloaded)"""
import os; os.environ["TF_CPP_MIN_LOG_LEVEL"]="3"
import tensorflow as tf
print("tf", tf.__version__)
def build(name, size):
    ctor = getattr(tf.keras.applications, name)
    base = ctor(include_top=False, weights=None, input_shape=(size, size, 3))
    x = tf.keras.layers.GlobalAveragePooling2D()(base.output)
    x = tf.keras.layers.Dropout(0.3)(x)
    out = tf.keras.layers.Dense(2, activation="softmax")(x)
    return base, tf.keras.Model(base.input, out)
def ntrain(m): return sum(int(tf.size(w)) for w in m.trainable_weights)
def ntotal(m): return sum(int(tf.size(w)) for w in m.weights)
for name, size in [("EfficientNetB0", 224), ("EfficientNetB2", 260)]:
    base, model = build(name, size)
    names = [l.name for l in base.layers]
    print(name, "base total", base.count_params(), "model total", model.count_params(), "layers", len(base.layers))
    print("  has block6a_expand_conv:", "block6a_expand_conv" in names, "idx", names.index("block6a_expand_conv"))
    # FE
    base.trainable = False; fe = ntrain(model)
    # PFT: unfreeze from block6a_expand_conv to top, BN frozen
    base.trainable = True; start = names.index("block6a_expand_conv")
    for i, l in enumerate(base.layers):
        l.trainable = (i >= start) and not isinstance(l, tf.keras.layers.BatchNormalization)
    pft = ntrain(model)
    # FFT: all except BN
    for l in base.layers:
        l.trainable = not isinstance(l, tf.keras.layers.BatchNormalization)
    fft = ntrain(model)
    print(f"  FE {fe:,} | PFT {pft:,} | FFT {fft:,} | total {ntotal(model):,}")
    # stage summary: blocks per stage
    import collections, re
    c = collections.Counter(re.match(r"block(\d)([a-z])", n).group(1) for n in names if re.match(r"block\d[a-z]_expand_conv|block\d[a-z]_dwconv$", n) and n.endswith("dwconv"))
    print("  blocks per stage", dict(sorted(c.items())))
    top = base.get_layer("top_conv"); print("  top_conv filters", top.filters)
