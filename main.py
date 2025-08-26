from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import ast, operator as op

app = FastAPI()
templates = Jinja2Templates(directory="templates")

# ---------------------------
# OOP: Calculator Class
# ---------------------------
class Calculator:
    def __init__(self):
        # Supported operators
        self._bin_ops = {
            ast.Add: op.add,
            ast.Sub: op.sub,
            ast.Mult: op.mul,
            ast.Div: op.truediv,
        }
        self._unary_ops = {
            ast.UAdd: op.pos,
            ast.USub: op.neg,
        }

    def evaluate(self, expression: str) -> float:
        try:
            node = ast.parse(expression, mode="eval")
            return self._eval(node.body)
        except ZeroDivisionError:
            return "Error: Division by zero"
        except Exception:
            return "Error: Invalid expression"

    def _eval(self, node):
        if isinstance(node, ast.Constant):  # numbers
            return node.value
        if isinstance(node, ast.BinOp):     # a + b, a * b
            if type(node.op) not in self._bin_ops:
                raise ValueError("Unsupported operator")
            return self._bin_ops[type(node.op)](
                self._eval(node.left), self._eval(node.right)
            )
        if isinstance(node, ast.UnaryOp):   # -a, +a
            if type(node.op) not in self._unary_ops:
                raise ValueError("Unsupported unary operator")
            return self._unary_ops[type(node.op)](self._eval(node.operand))
        raise ValueError("Invalid syntax")

calculator = Calculator()

# ---------------------------
# Routes
# ---------------------------
@app.get("/", response_class=HTMLResponse)
async def read_form(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "result": None})

@app.post("/", response_class=HTMLResponse)
async def calculate(request: Request, expression: str = Form(...)):
    result = calculator.evaluate(expression)
    return templates.TemplateResponse("index.html", {"request": request, "result": result})
