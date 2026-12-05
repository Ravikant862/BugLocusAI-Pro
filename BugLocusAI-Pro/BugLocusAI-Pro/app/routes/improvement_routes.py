import ast
from flask import Blueprint, request, jsonify, session

bp=Blueprint("improvement",__name__)

def guard(): return "user_id" in session

def parse(code):
    """Return the parsed tree and an optional syntax error consistently."""
    if not isinstance(code, str):
        return None, ValueError("Code must be a string.")
    try:
        return ast.parse(code), None
    except SyntaxError as error:
        return None, error

@bp.route("/api/refactor",methods=["POST"])
def refactor():
    if not guard(): return jsonify({"success":False,"message":"Authentication required."}),401
    d=request.get_json(silent=True)
    if d is None: d={}
    if not isinstance(d, dict): return jsonify({"success":False,"message":"Request body must be a JSON object."}),400
    code=d.get("code",""); tree,e=parse(code)
    if e:
        message = f"Syntax error on line {e.lineno}." if isinstance(e, SyntaxError) else str(e)
        return jsonify({"success":False,"message":message}),400
    functions=[n for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef))]
    long=[n for n in functions if len(getattr(n,"body",[]))>12]
    names=[n.name for n in functions if n.name.startswith(("temp","data","x","y","foo"))]
    suggestions=[]
    if long:suggestions.append(f"Split {len(long)} long function(s) into smaller units.")
    if names:suggestions.append("Replace generic names: "+", ".join(names[:5])+".")
    if not suggestions:suggestions=["No high-confidence structural refactor was found. Consider smaller functions, clearer names, less duplication, and separating I/O from business logic."]
    return jsonify({"success":True,"title":"AI refactoring plan","code":"\n".join("# "+s for s in suggestions),"summary":" · ".join(suggestions)})

@bp.route("/api/performance",methods=["POST"])
def performance():
    if not guard(): return jsonify({"success":False,"message":"Authentication required."}),401
    d=request.get_json(silent=True)
    if d is None: d={}
    if not isinstance(d, dict): return jsonify({"success":False,"message":"Request body must be a JSON object."}),400
    code=d.get("code", ""); tree,e=parse(code)
    if e:
        message = f"Syntax error on line {e.lineno}." if isinstance(e, SyntaxError) else str(e)
        return jsonify({"success":False,"message":message}),400
    nested=0; loops=list()
    for node in ast.walk(tree):
        if isinstance(node,(ast.For,ast.While)):
            loops.append(node)
            if any(isinstance(child,(ast.For,ast.While)) for child in ast.walk(node) if child is not node):nested+=1
    calls=sum(isinstance(n,ast.Call) for n in ast.walk(tree)); lines=len(code.splitlines())
    if nested: summary=f"Potential O(n²)-style work: {nested} loop(s) contain another loop. Review whether indexing, sets, maps or pre-computation can remove repeated work."
    elif len(loops)>4: summary=f"There are {len(loops)} loops across {lines} lines. Check repeated I/O and expensive calls inside loops."
    else: summary=f"No obvious nested-loop hotspot was found. Review {calls} function calls for repeated network/database work and unnecessary recomputation."
    return jsonify({"success":True,"title":"Performance review","analysis":{"summary":summary,"loops":len(loops),"calls":calls,"lines":lines}})
