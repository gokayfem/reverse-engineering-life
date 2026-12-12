from pathlib import Path
import json

# Leading lower-case letter denotes a source family. Each cut is specified
# in half seconds, quantized to the downbeat. Uppercase suffix is the incoming transition.
families = dict(
    v="volumes",
    a="materials",
    m="mechanical",
    g="sculpt",
    t="terrain",
    f="fibres",
    r="fur",
    l="leaves",
    c="construction",
    i="interfaces",
    x="shot",
    w="textiles",
)
titles = [
    "Light before matter",
    "A planet takes shape",
    "The work of water",
    "Inside a drop",
    "What survives",
    "Reaching for light",
    "The turn of the year",
    "How things hold",
    "A second nature",
    "The shape returns",
]
order = [
    # The image opens with the first light hitting dust. Echoes of a single ring.
    "v39:12 v38:9F v24:7N v21:6R v10:6L g03:5D v15:7H v40:7H v13:6F v32:5P v29:5R v30:5L v31:6H v33:4R v35:4P v34:6H v01:6N v20:4L v04:7F v18:5H",
    # Heat, rock, tectonics and dry channels.
    "v02:6F v14:4N a14:4C t13:6B t11:5R t19:5K t12:5H g09:4H g14:4K g13:4L g22:4K t20:5F t53:5K t05:6H t54:5P t03:5D t04:5L t16:4H t66:4D v08:6S t02:6F t65:5H t67:5L t49:4C g04:4K t55:4K t15:5L",
    # Tributary, erosion, flood, ocean.
    "t17:6F t01:6H t09:5L t07:6D t57:5F t56:6S t58:6D t24:5L t06:5H t63:5F t62:4L t64:5D t14:5R t47:4H t08:5L t35:4F t36:4H t37:4F t40:6D v09:6H a12:6F t18:7N a13:4C v26:6N",
    # Optical experiments become the first membrane.
    "i08:6R i09:7D i01:4H i02:5F i03:5B i06:4R i05:4P i04:4K i10:5L v12:4P v27:4K i07:4H v25:6N v16:5F a08:5C a10:5L a06:6R x01:16D x02:16M",
    # Colonies seen as rhythm, chemistry and branching.
    "x03:16D r01:3S r02:3F r03:3C g06:4K x04:16B r05:3N r06:3S r07:3F r08:3C r09:3K r10:3P r04:4F x05:16N f10:6C f02:5R a18:6P l05:6D a16:6S a20:6R",
    # Proliferation.
    "f01:6D f11:7B f08:4F l10:5H t22:5L t21:5H t44:4H t25:5L t23:6D l07:6N l04:5C l06:4F l08:4L l03:5H t45:6L t43:6F t41:5H t50:4H l09:5R t38:5D t52:5L t46:4H t48:5F t51:7H",
    # The landscape goes to sleep and returns. The cycle leaves a mark.
    "t32:6L l01:5F l02:6S t39:5C t26:5H t27:5L t33:6F l11:5B t42:6K t34:5H t28:5H t29:6N t30:6K a09:6R t60:5D t61:5C t10:4H t59:5H g01:6F t31:5L c14:5R c12:4K c09:4P c08:4H c15:4L c13:4D c10:4H",
    # The same patterns appear in construction, grain and weaving.
    "c06:4K c07:4L g08:5H c04:5F c03:4K c02:5D c01:5C c05:4P a07:6R g28:4S g26:4K g16:4R a15:5D a02:5L g20:6F f03:5L f04:5K a01:4F f09:5S g10:4H w10:3W w01:4D w02:3S w11:3W w03:3C w04:4L w05:3N w12:4H w13:3W w09:3K w08:3D w06:4F f07:5F f06:4C f05:5N c11:5L",
    # Assembly and motion.
    "v37:4L g11:3S g02:4K g12:4L g05:3S a19:4F g07:3D g23:3L g24:3P g21:3K g25:3H g17:3F w14:3C w07:3W m11:4H m03:4K m02:7S m04:5F m05:4H m07:6R m08:11J m01:5S m09:4D m10:5P m06:5S g19:5C a11:4P g18:5K",
    # Materials soften. The experiment folds back on itself.
    "g15:5N g27:4S a04:4F a17:4S a05:5R v17:5L v06:4H v03:5D v41:4L v07:5H v23:3P v22:4H v36:4R v11:4L v19:5F v05:5R v28:5P x06:16N x07:16D v40:7H v39:6F",
]
db = {
    i["key"]: i
    for i in json.loads(Path(__file__).with_name("snapshot.json").read_text())["items"]
    if i["decision"] == "approved"
}


def parse(token):
    s, n = token.split(":")
    k = families[s[0]] + "/" + s[1:]
    op = n[-1] if n[-1].isalpha() else "L"
    return k, int(n.rstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")), op


if __name__ == "__main__":
    used = set()
    for i, act in enumerate(order):
        cols = list(map(parse, act.split()))
        print(i + 1, len(cols), sum(m for k, m, op in cols), titles[i])
        used.update(k for k, m, op in cols)
    print("MISSING", set(db) - used, "EXTRA", used - set(db))
