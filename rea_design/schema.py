from jsonschema import Draft202012Validator

def obj(props, required):
    return dict(type="object", properties=props, required=required.split(), additionalProperties=False)

def string(pattern):
    return dict(type="string", pattern=pattern, maxLength=8192)

num = dict(type="number", minimum=-100000, maximum=100000)
positive = dict(type="number", exclusiveMinimum=0, maximum=100000)
dimension = dict(type="integer", minimum=1, maximum=8192)
color = string(r"^#[a-fA-F0-9]{6}$")
base = dict(id=string(r"^[a-zA-Z][\w-]{0,63}$"),
            box=dict(type="array", prefixItems=[num,num,positive,positive], minItems=4, maxItems=4),
            opacity=dict(type="number",minimum=0,maximum=1), visible=dict(type="boolean"))
def node(kind, fields, required):
    return obj(dict(**base, kind={"const":kind}, **fields),"id kind box "+required)

nodes = [
    node("rect",dict(fill=color,end=color,radius=num),"fill"),
    node("path",dict(fill=color,d=string(r"^[Mm][MmLlHhVvZzCcQqSsTtAa0-9., +\-]+$")),"fill d"),
    node("text",dict(fill=color,text=string(r"^[^\x00-\x1f]+$"),family=string(r"^[\w .-]+$"),
         bold=dict(type="boolean"),fontPx=positive,baseline=num,trackingPx=num),"fill text family fontPx baseline"),
    node("image",dict(src=string(r"^.+\.(png|jpg|jpeg)$"),radius=num),"src")
]
schema = obj(dict(version={"const":1},canvas=obj(dict(width=dimension,height=dimension,
             space={"const":"sRGB"}),"width height space"),
             nodes=dict(type="array",minItems=1,maxItems=500,items={"oneOf":nodes})),"version canvas nodes")
validator = Draft202012Validator(schema)

def validate(doc):
    error = next(validator.iter_errors(doc), None)
    if error:
        raise ValueError(f"{error.json_path} invalid or unsupported design value")
    ids = [n["id"] for n in doc["nodes"]]
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate layer ID")
    if doc["canvas"]["width"]*doc["canvas"]["height"] > 24000000:
        raise ValueError("Canvas exceeds 24 megapixels")
    for n in doc["nodes"]:
        if n.get("radius",0)<0:
            raise ValueError("Negative corner radius")
