import streamlit as st
import math
import cmath

# --- Page Config ---
st.set_page_config(
    page_title="Scientific Calculator",
    page_icon="🧮",
    layout="centered"
)

# --- Custom CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Share+Tech+Mono&family=Orbitron:wght@400;700;900&display=swap');

* { box-sizing: border-box; }

body, .stApp {
    background: #0a0e1a;
    font-family: 'Share Tech Mono', monospace;
}

.stApp {
    background: linear-gradient(135deg, #0a0e1a 0%, #0d1b2a 50%, #0a0e1a 100%);
}

h1, h2, h3 {
    font-family: 'Orbitron', sans-serif !important;
    color: #00d4ff !important;
    text-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
    letter-spacing: 2px;
}

.calc-display {
    background: linear-gradient(180deg, #050810 0%, #0a1020 100%);
    border: 1px solid #00d4ff33;
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 20px;
    box-shadow: 0 0 30px rgba(0, 212, 255, 0.1), inset 0 0 20px rgba(0,0,0,0.5);
    font-family: 'Share Tech Mono', monospace;
}

.display-expr {
    color: #4a9eff88;
    font-size: 13px;
    min-height: 18px;
    letter-spacing: 1px;
    margin-bottom: 6px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.display-main {
    color: #00d4ff;
    font-size: 36px;
    font-weight: bold;
    text-align: right;
    text-shadow: 0 0 15px rgba(0, 212, 255, 0.7);
    letter-spacing: 2px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.display-mode {
    color: #ff6b3588;
    font-size: 11px;
    letter-spacing: 3px;
    text-transform: uppercase;
    margin-top: 8px;
}

.history-item {
    background: #0d1525;
    border-left: 3px solid #00d4ff44;
    padding: 6px 12px;
    margin: 4px 0;
    border-radius: 4px;
    font-family: 'Share Tech Mono', monospace;
    font-size: 12px;
    color: #4a9eff;
}

.section-label {
    font-family: 'Orbitron', sans-serif;
    font-size: 10px;
    letter-spacing: 3px;
    color: #ff6b3566;
    text-transform: uppercase;
    margin: 12px 0 6px 0;
}

div[data-testid="stButton"] button {
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 15px !important;
    font-weight: bold !important;
    border-radius: 8px !important;
    border: 1px solid #1a2a3a !important;
    transition: all 0.15s ease !important;
    letter-spacing: 0.5px !important;
    width: 100% !important;
    padding: 10px 4px !important;
}

div[data-testid="stButton"] button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 4px 15px rgba(0, 212, 255, 0.3) !important;
}

div[data-testid="stButton"] button:active {
    transform: translateY(0px) !important;
}

.stSelectbox label, .stRadio label {
    color: #4a9eff !important;
    font-family: 'Share Tech Mono', monospace !important;
    font-size: 12px !important;
    letter-spacing: 1px !important;
}

.stRadio div[role="radiogroup"] label {
    color: #00d4ff !important;
    font-size: 13px !important;
}

hr {
    border-color: #00d4ff22 !important;
}
</style>
""", unsafe_allow_html=True)


# ─── Session State Init ────────────────────────────────────────────────────────
def init_state():
    defaults = {
        "display": "0",
        "expression": "",
        "prev_result": None,
        "operator": None,
        "new_input": True,
        "history": [],
        "angle_mode": "DEG",
        "memory": 0.0,
        "error": False,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_state()
s = st.session_state


# ─── Helper Functions ──────────────────────────────────────────────────────────
def to_rad(x):
    return math.radians(x) if s.angle_mode == "DEG" else x

def from_rad(x):
    return math.degrees(x) if s.angle_mode == "DEG" else x

def safe_eval(expr):
    """Safely evaluate a math expression string."""
    allowed = {
        'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
        'asin': math.asin, 'acos': math.acos, 'atan': math.atan,
        'sinh': math.sinh, 'cosh': math.cosh, 'tanh': math.tanh,
        'sqrt': math.sqrt, 'log': math.log10, 'ln': math.log,
        'log2': math.log2, 'exp': math.exp, 'abs': abs,
        'pi': math.pi, 'e': math.e, 'factorial': math.factorial,
        'ceil': math.ceil, 'floor': math.floor, 'pow': pow,
        '__builtins__': {}
    }
    return eval(expr, {"__builtins__": {}}, allowed)

def fmt(val):
    """Format a number for display."""
    if isinstance(val, complex):
        if val.imag == 0:
            val = val.real
        else:
            return f"{val.real:.8g}+{val.imag:.8g}i"
    if isinstance(val, float):
        if val == int(val) and abs(val) < 1e15:
            return str(int(val))
        return f"{val:.10g}"
    return str(val)

def push_history(expr, result):
    s.history.insert(0, f"{expr} = {result}")
    if len(s.history) > 15:
        s.history.pop()

def set_error(msg="ERROR"):
    s.display = msg
    s.error = True
    s.new_input = True
    s.expression = ""

def clear_all():
    s.display = "0"
    s.expression = ""
    s.prev_result = None
    s.operator = None
    s.new_input = True
    s.error = False

def input_digit(d):
    if s.error:
        clear_all()
    if s.new_input:
        s.display = str(d)
        s.new_input = False
    else:
        if s.display == "0" and d != ".":
            s.display = str(d)
        elif d == "." and "." in s.display:
            return
        else:
            if len(s.display) < 16:
                s.display += str(d)

def input_operator(op):
    if s.error:
        return
    try:
        current = float(s.display)
    except:
        return
    if s.prev_result is not None and not s.new_input:
        result = compute(s.prev_result, current, s.operator)
        s.display = fmt(result)
        s.prev_result = result
    else:
        s.prev_result = current
    s.operator = op
    s.expression = f"{fmt(s.prev_result)} {op}"
    s.new_input = True

def compute(a, b, op):
    if op == "+": return a + b
    if op == "−": return a - b
    if op == "×": return a * b
    if op == "÷":
        if b == 0: raise ZeroDivisionError
        return a / b
    if op == "xʸ": return a ** b
    if op == "ʸ√x":
        if b == 0: raise ZeroDivisionError
        return a ** (1/b)
    if op == "mod": return a % b
    return b

def equals():
    if s.error:
        return
    try:
        current = float(s.display)
        if s.prev_result is not None and s.operator:
            result = compute(s.prev_result, current, s.operator)
            expr = f"{fmt(s.prev_result)} {s.operator} {fmt(current)}"
            push_history(expr, fmt(result))
            s.display = fmt(result)
            s.expression = expr
            s.prev_result = None
            s.operator = None
            s.new_input = True
    except ZeroDivisionError:
        set_error("DIV/0 ERR")
    except Exception:
        set_error()

def apply_func(func_name):
    if s.error:
        clear_all(); return
    try:
        x = float(s.display)
        fn = func_name
        if fn == "sin":    result = math.sin(to_rad(x))
        elif fn == "cos":  result = math.cos(to_rad(x))
        elif fn == "tan":
            if abs(math.cos(to_rad(x))) < 1e-10: raise ValueError("undefined")
            result = math.tan(to_rad(x))
        elif fn == "sin⁻¹": result = from_rad(math.asin(x))
        elif fn == "cos⁻¹": result = from_rad(math.acos(x))
        elif fn == "tan⁻¹": result = from_rad(math.atan(x))
        elif fn == "sinh":  result = math.sinh(x)
        elif fn == "cosh":  result = math.cosh(x)
        elif fn == "tanh":  result = math.tanh(x)
        elif fn == "√x":    result = math.sqrt(x)
        elif fn == "x²":    result = x ** 2
        elif fn == "x³":    result = x ** 3
        elif fn == "1/x":
            if x == 0: raise ZeroDivisionError
            result = 1 / x
        elif fn == "log":   result = math.log10(x)
        elif fn == "ln":    result = math.log(x)
        elif fn == "log₂":  result = math.log2(x)
        elif fn == "eˣ":    result = math.exp(x)
        elif fn == "10ˣ":   result = 10 ** x
        elif fn == "2ˣ":    result = 2 ** x
        elif fn == "x!":
            if x < 0 or x != int(x): raise ValueError
            result = math.factorial(int(x))
        elif fn == "|x|":   result = abs(x)
        elif fn == "ceil":  result = math.ceil(x)
        elif fn == "floor": result = math.floor(x)
        elif fn == "+/−":   result = -x
        elif fn == "%":     result = x / 100
        else: return

        push_history(f"{fn}({fmt(x)})", fmt(result))
        s.display = fmt(result)
        s.expression = f"{fn}({fmt(x)})"
        s.new_input = True
    except ZeroDivisionError:
        set_error("DIV/0 ERR")
    except (ValueError, OverflowError):
        set_error("MATH ERR")


# ─── UI Layout ─────────────────────────────────────────────────────────────────
st.markdown("<h1 style='text-align:center; font-size:22px; margin-bottom:4px;'>⬡ SCIENTIFIC CALCULATOR</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#4a9eff66; font-family:Share Tech Mono; font-size:11px; letter-spacing:3px; margin-bottom:20px;'>STREAMLIT EDITION</p>", unsafe_allow_html=True)

# Display
expr_text = s.expression if s.expression else "&nbsp;"
st.markdown(f"""
<div class="calc-display">
  <div class="display-expr">{expr_text}</div>
  <div class="display-main">{s.display}</div>
  <div class="display-mode">MODE: {s.angle_mode} &nbsp;|&nbsp; MEM: {fmt(s.memory)}</div>
</div>
""", unsafe_allow_html=True)

# Angle mode toggle
col_a, col_b = st.columns([1, 2])
with col_a:
    mode = st.radio("Angle:", ["DEG", "RAD"], horizontal=True,
                    index=0 if s.angle_mode == "DEG" else 1)
    s.angle_mode = mode

st.markdown("<hr>", unsafe_allow_html=True)

# ─── Button Rows ───────────────────────────────────────────────────────────────
def btn(label, key=None, color="#0d1525", text_color="#00d4ff"):
    k = key or f"btn_{label}"
    style = f"""
    <style>
    div[data-testid="stButton"] button[kind="secondary"][data-key="{k}"] {{
        background: {color} !important;
        color: {text_color} !important;
        border-color: {text_color}33 !important;
    }}
    </style>
    """
    st.markdown(style, unsafe_allow_html=True)
    return st.button(label, key=k, use_container_width=True)

# Row 0: Memory
st.markdown("<div class='section-label'>Memory</div>", unsafe_allow_html=True)
r0 = st.columns(5)
with r0[0]:
    if btn("MC", "mc", "#1a0a0a", "#ff4444"):
        s.memory = 0.0
with r0[1]:
    if btn("MR", "mr", "#0a1a0a", "#44ff88"):
        s.display = fmt(s.memory); s.new_input = True
with r0[2]:
    if btn("M+", "mplus", "#0a1a0a", "#44ff88"):
        try: s.memory += float(s.display)
        except: pass
with r0[3]:
    if btn("M−", "mminus", "#0a1a0a", "#44ff88"):
        try: s.memory -= float(s.display)
        except: pass
with r0[4]:
    if btn("MS", "ms", "#0a1a0a", "#44ff88"):
        try: s.memory = float(s.display)
        except: pass

# Row 1: Trig
st.markdown("<div class='section-label'>Trigonometry</div>", unsafe_allow_html=True)
r1 = st.columns(6)
trig_fns = ["sin", "cos", "tan", "sin⁻¹", "cos⁻¹", "tan⁻¹"]
for i, fn in enumerate(trig_fns):
    with r1[i]:
        if btn(fn, f"tf{i}", "#0a0d1f", "#4a9eff"):
            apply_func(fn)

# Row 2: Hyperbolic & Log
st.markdown("<div class='section-label'>Hyperbolic / Logarithm</div>", unsafe_allow_html=True)
r2 = st.columns(6)
hyp_fns = ["sinh", "cosh", "tanh", "log", "ln", "log₂"]
for i, fn in enumerate(hyp_fns):
    with r2[i]:
        if btn(fn, f"hf{i}", "#0a0d1f", "#a78bfa"):
            apply_func(fn)

# Row 3: Power / Root
st.markdown("<div class='section-label'>Power & Root</div>", unsafe_allow_html=True)
r3 = st.columns(7)
pow_fns = [("x²","x²"),("x³","x³"),("xʸ","xʸ"),("√x","√x"),("eˣ","eˣ"),("10ˣ","10ˣ"),("2ˣ","2ˣ")]
for i,(lbl,fn) in enumerate(pow_fns):
    with r3[i]:
        if btn(lbl, f"pf{i}", "#0a1015", "#fb923c"):
            if fn in ("xʸ", "ʸ√x"):
                input_operator(fn)
            else:
                apply_func(fn)

# Row 4: Misc functions
r4 = st.columns(7)
misc = [("1/x","1/x"),("x!","x!"),("ʸ√x","ʸ√x"),("|x|","|x|"),("ceil","ceil"),("floor","floor"),("mod","mod")]
for i,(lbl,fn) in enumerate(misc):
    with r4[i]:
        if btn(lbl, f"mf{i}", "#0a1010", "#34d399"):
            if fn in ("mod",):
                input_operator(fn)
            else:
                apply_func(fn)

st.markdown("<div class='section-label'>Constants & Misc</div>", unsafe_allow_html=True)
r5 = st.columns(5)
with r5[0]:
    if btn("π", "pi_btn", "#100a1a", "#c084fc"):
        s.display = fmt(math.pi); s.new_input = True
with r5[1]:
    if btn("e", "e_btn", "#100a1a", "#c084fc"):
        s.display = fmt(math.e); s.new_input = True
with r5[2]:
    if btn("+/−", "neg_btn", "#0d0d0d", "#94a3b8"):
        apply_func("+/−")
with r5[3]:
    if btn("%", "pct_btn", "#0d0d0d", "#94a3b8"):
        apply_func("%")
with r5[4]:
    if btn("( )", "par_btn", "#0d0d0d", "#94a3b8"):
        pass  # placeholder for bracket logic

# ─── Main Keypad ───────────────────────────────────────────────────────────────
st.markdown("<div class='section-label'>Keypad</div>", unsafe_allow_html=True)

rows_digits = [
    [("AC","ac","#1a0505","#ff4444"), ("⌫","bs","#1a0a05","#ff8c44"), ("÷","div","#0a1020","#00d4ff")],
    [("7","d7","#0a1020","#e2e8f0"), ("8","d8","#0a1020","#e2e8f0"), ("9","d9","#0a1020","#e2e8f0"), ("×","mul","#0a1020","#00d4ff")],
    [("4","d4","#0a1020","#e2e8f0"), ("5","d5","#0a1020","#e2e8f0"), ("6","d6","#0a1020","#e2e8f0"), ("−","sub","#0a1020","#00d4ff")],
    [("1","d1","#0a1020","#e2e8f0"), ("2","d2","#0a1020","#e2e8f0"), ("3","d3","#0a1020","#e2e8f0"), ("+","add","#0a1020","#00d4ff")],
    [("0","d0","#0a1020","#e2e8f0"), (".","dot","#0a1020","#e2e8f0"), ("=","eq","#003a5c","#00d4ff")],
]

for row in rows_digits:
    cols = st.columns(len(row))
    for i, (lbl, key, bg, fg) in enumerate(row):
        with cols[i]:
            if btn(lbl, key, bg, fg):
                if lbl == "AC":
                    clear_all()
                elif lbl == "⌫":
                    if not s.error and not s.new_input:
                        s.display = s.display[:-1] or "0"
                elif lbl == "=":
                    equals()
                elif lbl in ("+", "−", "×", "÷"):
                    input_operator(lbl)
                elif lbl == ".":
                    input_digit(".")
                else:
                    input_digit(lbl)

# ─── History ───────────────────────────────────────────────────────────────────
if s.history:
    st.markdown("<hr>", unsafe_allow_html=True)
    st.markdown("<div class='section-label'>Calculation History</div>", unsafe_allow_html=True)
    for item in s.history[:8]:
        st.markdown(f"<div class='history-item'>{item}</div>", unsafe_allow_html=True)
    if st.button("Clear History", key="clrhist"):
        s.history = []

 
