"""A tiny bounded interpreter for introductory Python syntax.

This DOES NOT use exec/eval or import arbitrary code. It accepts a small
allowlist of syntax and plain values only. It is a learning simulator, not
a general Python runtime or OS sandbox.
"""
import ast
import operator

MAX_SOURCE = 6000
MAX_STEPS = 1500
MAX_OUTPUT = 4000
MAX_VALUES = 200
MAX_TEXT = 1000
MAX_INT = 10**9

class LearningError(Exception):
    pass

class Interpreter:
    def __init__(self):
        self.vars = {}
        self.output = []
        self.output_chars = 0
        self.steps = 0
        self.iterations = 0
        self.used = set()

    def tick(self):
        self.steps += 1
        if self.steps > MAX_STEPS:
            raise LearningError("This exercise exceeded the step limit. Try a shorter loop.")

    def name(self, name):
        if not name.isidentifier() or name.startswith("_") or len(name) > 40:
            raise LearningError("Use an ordinary variable name.")
        return name

    def check(self, value, depth=0, budget=None):
        if budget is None:
            budget=[1000]
        budget[0]-=1
        if budget[0]<0:
            raise LearningError('Use a smaller nested collection.')
        if depth > 4:
            raise LearningError("This learning console supports small, simple values.")
        t = type(value)
        if t is int and abs(value) > MAX_INT:
            raise LearningError("Use smaller numbers in this learning console.")
        if t is float and not -MAX_INT <= value <= MAX_INT:
            raise LearningError("Use smaller finite numbers.")
        if t is str and len(value) > MAX_TEXT:
            raise LearningError("Use shorter text.")
        if t is list or t is tuple:
            if len(value)>MAX_VALUES:
                raise LearningError("Use a smaller collection.")
            for x in value:
                self.check(x, depth+1, budget)
        elif t is dict:
            if len(value)>MAX_VALUES:
                raise LearningError("Use a smaller dictionary.")
            for k,v in value.items():
                self.check(k,depth+1,budget); self.check(v,depth+1,budget)
        elif t not in (int,float,str,bool,type(None)):
            raise LearningError("This value type isn't supported.")
        return value

    def assign(self,target,value):
        if not isinstance(target,ast.Name):
            raise LearningError("Assign to a variable name, e.g. total = 0.")
        k=self.name(target.id)
        if len(self.vars)>=64 and k not in self.vars:
            raise LearningError("Too many variables.")
        self.vars[k]=self.check(value)

    def binary(self,op,a,b):
        if isinstance(op,ast.Mult):
            if isinstance(a,(str,list,tuple)) or isinstance(b,(str,list,tuple)):
                seq,n=(a,b) if isinstance(a,(str,list,tuple)) else (b,a)
                if type(n) is not int or n<0 or n>MAX_VALUES or len(seq)*n>MAX_TEXT:
                    raise LearningError("Use a smaller repetition.")
        self.used.add(type(op))
        funcs={ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,
               ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod}
        if type(op) not in funcs or (type(op) is ast.Mod and isinstance(a,str)):
            raise LearningError("This operator is not supported in the beginner console.")
        return self.check(funcs[type(op)](a,b))

    def expr(self,n):
        self.tick()
        self.used.add(type(n))
        if isinstance(n,ast.Constant):
            return self.check(n.value)
        if isinstance(n,ast.Name):
            k=self.name(n.id)
            if k not in self.vars:
                raise LearningError(f"Variable '{k}' has not been assigned yet.")
            return self.vars[k]
        if isinstance(n,(ast.List,ast.Tuple)):
            vals=[self.expr(x) for x in n.elts]
            return self.check(vals if isinstance(n,ast.List) else tuple(vals))
        if isinstance(n,ast.Dict):
            if any(k is None for k in n.keys):
                raise LearningError("Dictionary unpacking is not supported.")
            return self.check({self.expr(k):self.expr(v) for k,v in zip(n.keys,n.values)})
        if isinstance(n,ast.BinOp):
            return self.binary(n.op,self.expr(n.left),self.expr(n.right))
        if isinstance(n,ast.UnaryOp):
            val=self.expr(n.operand)
            f={ast.UAdd:operator.pos,ast.USub:operator.neg,ast.Not:operator.not_}.get(type(n.op))
            if not f:
                raise LearningError("Unsupported unary operator.")
            return self.check(f(val))
        if isinstance(n,ast.BoolOp):
            result=self.expr(n.values[0])
            for item in n.values[1:]:
                if isinstance(n.op,ast.And) and not result or isinstance(n.op,ast.Or) and result:
                    break
                result=self.expr(item)
            return result
        if isinstance(n,ast.Compare):
            funcs={ast.Eq:operator.eq,ast.NotEq:operator.ne,ast.Lt:operator.lt,
                   ast.LtE:operator.le,ast.Gt:operator.gt,ast.GtE:operator.ge}
            a=self.expr(n.left)
            for op,right in zip(n.ops,n.comparators):
                b=self.expr(right)
                if type(op) not in funcs:
                    raise LearningError("Try a simple comparison such as == or >=.")
                if not funcs[type(op)](a,b):
                    return False
                a=b
            return True
        if isinstance(n,ast.Subscript):
            container = self.expr(n.value)
            self.used.add(type(container))
            return self.check(container[self.expr(n.slice)])
        if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and not n.keywords:
            fn=n.func.id
            if fn not in {"print","len","range","int","str","sum","min","max","abs","round"}:
                raise LearningError(f"'{fn}' isn't a supported learning function.")
            args=[self.expr(x) for x in n.args]
            if fn=="print":
                if len(args)>12:
                    raise LearningError("Print fewer values at once.")
                msg=" ".join(str(x) for x in args)+"\n"
                self.output_chars+=len(msg)
                if self.output_chars>MAX_OUTPUT:
                    raise LearningError("Output limit reached.")
                self.output.append(msg)
                return None
            if fn=="range":
                if not 1<=len(args)<=3 or any(type(a) is not int for a in args):
                    raise LearningError("range needs one to three whole numbers.")
                val=range(*args)
                if len(val)>MAX_VALUES:
                    raise LearningError("Use a smaller range (at most 200 items).")
                return self.check(list(val))
            if fn=="int" and len(args)==1 and isinstance(args[0],str) and len(args[0])>12:
                raise LearningError("Use shorter numeric text.")
            if fn=="round" and len(args)==2 and (type(args[1]) is not int or abs(args[1])>10):
                raise LearningError("Round to between -10 and 10 places.")
            f={"len":len,"int":int,"str":str,"sum":sum,"min":min,"max":max,"abs":abs,"round":round}[fn]
            return self.check(f(*args))
        raise LearningError("Unsupported syntax. This console only supports basic Python expressions, lists, dictionaries, if and for loops.")

    def block(self,stmts):
        for n in stmts:
            self.tick()
            self.used.add(type(n))
            if isinstance(n,ast.Assign):
                if len(n.targets)!=1:
                    raise LearningError("Use one assignment target.")
                self.assign(n.targets[0],self.expr(n.value))
            elif isinstance(n,ast.AugAssign) and isinstance(n.target,ast.Name):
                self.assign(n.target,self.binary(n.op,self.expr(n.target),self.expr(n.value)))
            elif isinstance(n,ast.Expr):
                self.expr(n.value)
            elif isinstance(n,ast.If):
                self.block(n.body if self.expr(n.test) else n.orelse)
            elif isinstance(n,ast.For) and not n.orelse:
                vals=self.expr(n.iter)
                if type(vals) not in (list,tuple,str,dict) or len(vals)>MAX_VALUES:
                    raise LearningError("Use a short list or range for your loop.")
                for v in vals:
                    self.iterations += 1
                    self.tick()
                    self.assign(n.target,v)
                    self.block(n.body)
            elif isinstance(n,ast.Pass):
                continue
            else:
                raise LearningError("This beginner console doesn't support that statement. It cannot run imports, shell commands, files, network requests, functions or while loops.")

# Only executed constructs count. A printed answer alone is insufficient.
PRACTICE = {
    "variables": ({ast.Assign, ast.Add, ast.Name}, "Assign a number, add to it and use the variable."),
    "decisions": ({ast.If, ast.Compare}, "Use an if statement to compare the score with the pass mark."),
    "lists": ({list}, "Read a list element using its index."),
    "loops": ({ast.For, ast.Add, ast.Name}, "Build the running total with addition inside your loop."),
    "dict": ({dict}, "Look up the status in the dictionary using its key."),
    "count": ({ast.For, ast.If, ast.Compare, ast.Add}, "Loop through the labels and count matches with an if statement."),
}


def run(source, *, require_loop=False, exercise=None):
    if not isinstance(source,str) or len(source)>MAX_SOURCE:
        return {"ok":False,"output":"","error":"Enter up to 6,000 characters of Python."}
    i=Interpreter()
    try:
        tree=ast.parse(source,mode="exec")
        if sum(1 for _ in ast.walk(tree))>350:
            raise LearningError("This exercise is too large. Use a smaller program.")
        i.block(tree.body)
        if (require_loop or exercise in ("loops", "count")) and not i.iterations:
            raise LearningError("Try a for loop. Add each number to your total, then print the total once outside the loop.")
        if exercise in PRACTICE:
            required, hint = PRACTICE[exercise]
            if not required <= i.used:
                raise LearningError(hint)
        return {"ok":True,"output":"".join(i.output),"error":""}
    except SyntaxError as e:
        err=f"Line {e.lineno}: {e.msg}. Check your spelling and indentation."
    except (LearningError,TypeError,ValueError,ZeroDivisionError,KeyError,IndexError,OverflowError,RecursionError) as e:
        err=str(e)[:250] or "This example could not be evaluated."
    return {"ok":False,"output":"".join(i.output),"error":err}

CHALLENGES=(
    {"id":"hello","title":"Hello, Python","level":"01 · Foundations","objective":"Display a message using print().","task":"Change the text so the console displays Hello AEGIS!","starter":'print("Hello")\n',"hint":"Write print() with the desired text inside quotation marks.","expected":"Hello AEGIS!\n"},
    {"id":"variables","title":"Make a score","level":"02 · Foundations","objective":"Store a number in a variable and use arithmetic.","task":"Set points to 7. Add 3, then print the total.","starter":"points = 7\n# add 3 and display the total\n","hint":"Use points = points + 3, then print(points).","expected":"10\n"},
    {"id":"decisions","title":"A simple decision","level":"03 · Foundations","objective":"Use an if statement and comparison.","task":"A score of 12 earns a Pass when it is at least 10. Print Pass using an if statement.","starter":"score = 12\n# write your if statement\n","hint":"The condition is score >= 10. Indent the print line beneath the if.","expected":"Pass\n"},
    {"id":"lists","title":"Read a list","level":"04 · Foundations","objective":"Use a zero-based list index.","task":"Print the second color from the list.","starter":'colors = ["mint", "blue", "gold"]\n# print the second color\n',"hint":"The second item is at index 1.","expected":"blue\n"},
    {"id":"loops","title":"Count with a loop","level":"05 · Applied","objective":"Use range() and an accumulator.","task":"Add the numbers 0 through 4 and print the total once, after the loop.","starter":"total = 0\nfor n in range(5):\n    # update total\n    pass\nprint(total)\n","hint":"Inside the loop, add n to total. The printed result should be 10.","expected":"10\n"},
    {"id":"dict","title":"Read fictional event data","level":"06 · Applied","objective":"Read a dictionary value using its key.","task":"Print the status recorded in this synthetic event.","starter":'event = {"status": "review", "count": 2}\n# print the status\n',"hint":"Use event[\"status\"].","expected":"review\n"},
    {"id":"count","title":"Mini project: event summary","level":"07 · Applied","objective":"Combine a list, loop and condition.","task":"Count the fictional review labels and print the count. Use only the supplied synthetic list.","starter":'events = ["ok", "review", "ok", "review", "review"]\ncount = 0\n# loop through events and count review\nprint(count)\n',"hint":"Inside a for event in events loop, check if event == \"review\" and add 1 to count.","expected":"3\n"},
)
CHALLENGE_MAP={x["id"]:x for x in CHALLENGES}
