"""Source-level proof for function relocation; never executes scientific code."""
from __future__ import annotations
import ast
import hashlib
import importlib.util
from collections import Counter
from pathlib import Path


def module_name(path):
    parts=Path(path).with_suffix('').parts
    if parts[0]=='src': parts=parts[1:]
    return '.'.join(parts[:-1] if parts[-1]=='__init__' else parts)


def import_bindings(tree,module):
    package=module if module.endswith('.__init__') else module.rpartition('.')[0]
    result={}
    for node in ast.walk(tree):
        if isinstance(node,ast.Import):
            for item in node.names:
                result[item.asname or item.name.split('.')[0]]=item.name if item.asname else item.name.split('.')[0]
        elif isinstance(node,ast.ImportFrom):
            base=importlib.util.resolve_name('.'*node.level+(node.module or ''),package) if node.level else node.module or ''
            for item in node.names:
                result[item.asname or item.name]=base+'.'+item.name
    for node in tree.body:
        if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
            result[node.name]=module+'.'+node.name
        elif isinstance(node,(ast.Assign,ast.AnnAssign)):
            targets=node.targets if isinstance(node,ast.Assign) else [node.target]
            for target in targets:
                for name in ast.walk(target):
                    if isinstance(name,ast.Name): result[name.id]=module+'.'+name.id
    return result


def resolve_reference(node,bindings):
    if isinstance(node,ast.Name): return bindings.get(node.id)
    if isinstance(node,ast.Attribute):
        base=resolve_reference(node.value,bindings)
        return base+'.'+node.attr if base else None
    return None


def canonical_reference(reference,moves,renames):
    if reference is None: return None
    for old,new in sorted(moves.items(),key=lambda pair:len(pair[0]),reverse=True):
        if reference==old or reference.startswith(old+'.'):
            return new+reference[len(old):]
    for old,new in renames.items():
        if reference==old or reference.startswith(old+'.'):
            return new+reference[len(old):]
    return reference


def affected(reference,moves,renames):
    if reference is None: return False
    return any(reference==p or reference.startswith(p+'.') for p in [*moves,*moves.values(),*renames,*renames.values()])


def normalized(node,bindings,moves,renames):
    class Normalize(ast.NodeTransformer):
        def generic_visit(self,n):
            n=super().generic_visit(n)
            if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                if n.body and isinstance(n.body[0],ast.Expr) and isinstance(n.body[0].value,ast.Constant) and isinstance(n.body[0].value.value,str): n.body.pop(0)
            return n
        def visit_Import(self,n): return None
        def visit_ImportFrom(self,n): return None
        def visit_Expr(self,n):
            if isinstance(n.value,ast.Call) and ast.unparse(n.value.func) in ('sys.path.insert','sys.path.append'): return None
            return self.generic_visit(n)
        def visit_Attribute(self,n):
            ref=resolve_reference(n,bindings)
            if affected(ref,moves,renames):
                return ast.copy_location(ast.Name(id='REFERENCE:'+canonical_reference(ref,moves,renames),ctx=n.ctx),n)
            return self.generic_visit(n)
        def visit_Name(self,n):
            ref=bindings.get(n.id)
            if isinstance(n.ctx,ast.Load) and affected(ref,moves,renames):
                return ast.copy_location(ast.Name(id='REFERENCE:'+canonical_reference(ref,moves,renames),ctx=n.ctx),n)
            return n
    # Round-trip to avoid mutating the tree/bindings used for the other records.
    wrapped=ast.parse(ast.unparse(node))
    tree=Normalize().visit(wrapped)
    if not tree.body: return None
    return hashlib.sha256(ast.dump(tree,include_attributes=False).encode()).hexdigest()


def inventory(root,paths,moves,renames):
    counts=Counter(); origins={}
    for path in paths:
        tree=ast.parse((root/path).read_text(encoding='utf8'))
        bindings=import_bindings(tree,module_name(path))
        for i,node in enumerate(tree.body):
            if isinstance(node,ast.Expr) and isinstance(node.value,ast.Constant) and isinstance(node.value.value,str): continue
            digest=normalized(node,bindings,moves,renames)
            if digest:
                counts[digest]+=1
                origins.setdefault(digest,[]).append(path+':'+getattr(node,'name',str(i+1)))
    return dict(counts),origins
