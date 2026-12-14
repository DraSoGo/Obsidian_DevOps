# General Prerequisites

> [!NOTE]
> YAML is the indentation-based format used by most DevOps configuration (Compose, Kubernetes, CI). JSONPath is a small query language for pulling values out of JSON (and YAML converted to JSON).

## YAML

### Why YAML
- Human-friendly format for structured data, mostly used for configuration files.
- Same data as XML / JSON, but with less punctuation.

| **Format** | **Same "server" record** |
| --- | --- |
| XML | `<Server><name>Server1</name>...</Server>` |
| JSON | `{"Servers": [{"name": "Server1", ...}]}` |
| YAML | `Servers:` then `- name: Server1` |

``` yaml
Servers:
  - name: Server1
    owner: John
    created: 12232012
    status: active
```

### Building blocks

| **Construct** | **Syntax** | **Example** |
| --- | --- | --- |
| Key-value pair | `key: value` (colon + space) | `Fruit: Apple` |
| List (sequence) | `- item` (dash + space) | `- Orange` |
| Dictionary (mapping) | key with indented child keys | `Banana:` / `  Calories: 105` |
| Comment | `#` to end of line | `# note` |

``` yaml
Fruit: Apple          # key-value
Fruits:               # list
  - Orange
  - Apple
Banana:               # dictionary
  Calories: 105
  Fat: 0.4 g
  Carbs: 27 g
```

### Indentation rules
- Indentation (spaces) defines structure; siblings must share the same indent.
- Never mix tabs and spaces. Two spaces per level is the usual convention.
- Indenting `Fat` deeper than `Calories` makes it a child of `Calories`, which is invalid (a key cannot hold both a scalar and a mapping) and gives errors like `mapping values are not allowed here`.

### Nesting: lists of dictionaries

Combine both types for complex data. A list where each item is a dictionary is the most common pattern in config files.

``` yaml
Cars:
  - Color: Blue
    Model:
      Name: Corvette
      Year: 1995
    Transmission: Manual
    Price: "$20,000"
  - Color: Grey
    Model:
      Name: Corvette
      Year: 1995
    Transmission: Manual
    Price: "$22,000"
```

### Dictionary vs list

|  | **Dictionary (mapping)** | **List (sequence)** |
| --- | --- | --- |
| Order | Unordered: reordering keys gives the same object | Ordered: reordering items gives a different list |
| Use for | One object with named properties (one car) | Many items of the same kind (many cars) |

### Where you meet it

Docker Compose files, Kubernetes manifests, GitHub Actions and other CI configs, Ansible playbooks.

## JSON and JSONPath

### YAML vs JSON

|  | **YAML** | **JSON** |
| --- | --- | --- |
| Style | Indentation, minimal punctuation | Braces, brackets, quotes, commas |
| Object | Indented mapping | `{ }` |
| Array | `- item` | `[ ]` |
| Typical use | Human-edited config | APIs, data exchange between services |

The two convert cleanly (online converters such as [json2yaml.com](http://json2yaml.com), or a few lines in any language).

``` json
{
  "car": {
    "color": "blue",
    "price": "$20,000",
    "wheels": [
      { "model": "X345ERT", "location": "front-right" },
      { "model": "X346GRX", "location": "front-left" },
      { "model": "X236DEM", "location": "rear-right" },
      { "model": "X987XMV", "location": "rear-left" }
    ]
  }
}
```

``` yaml
car:
  color: blue
  price: "$20,000"
  wheels:
    - model: X345ERT
      location: front-right
    - model: X346GRX
      location: front-left
    # ...
```

### JSONPath syntax

JSONPath is to JSON what XPath is to XML: an expression that walks the document and returns the matching nodes.

| **Element** | **Meaning** | **Example** |
| --- | --- | --- |
| `$` | Root of the document | `$` |
| `.key` | Child property (dot notation) | `$.car.color` |
| `['key']` | Child property (bracket notation) | `$['car']` |
| `[n]` | Array element by index (0-based) | `$[0]` |
| `[a,b]` | Several indices | `$[0,3]` |
| `[a:b]` | Slice, index `a` up to but not including `b` | `$[1:3]` |
| `[?( )]` | Filter | `$[?(@ > 40)]` |
| `@` | Current element inside a filter | `@.location` |

> [!NOTE]
> Most engines return results wrapped in an array, e.g. `$.car.color` gives `["blue"]`. Exact behaviour varies slightly between implementations.

### Dictionaries

``` json
{
  "car": { "color": "blue",  "price": "$20,000" },
  "bus": { "color": "white", "price": "$120,000" }
}
```

| **Query** | **Result** |
| --- | --- |
| `$.car` | `[{"color": "blue", "price": "$20,000"}]` |
| `$.car.color` | `["blue"]` |
| `$.bus.price` | `["$120,000"]` |

If everything sits under a parent key, include it: `$.vehicles.car.color`.

### Lists

For the root array `["car", "bus", "truck", "bike"]`:

| **Query** | **Result** |
| --- | --- |
| `$[0]` | `["car"]` |
| `$[3]` | `["bike"]` |
| `$[0,3]` | `["car", "bike"]` |
| `$[1:3]` | `["bus", "truck"]` |

### Dictionaries and lists combined

Using the `car` / `wheels` document above:

| **Query** | **Result** |
| --- | --- |
| `$.car.wheels` | the whole wheels array |
| `$.car.wheels[1]` | `[{"model": "X346GRX", "location": "front-left"}]` |
| `$.car.wheels[1].model` | `["X346GRX"]` |

### Criteria (filters)

Filters select elements by condition instead of fixed position: `?( )` holds the test, `@` is each element in turn.

``` text
$[?(@ > 40)]
```

On `[12, 43, 23, 12, 56, 43, 93, 32, 45, 63, 27, 8, 78]` this returns `[43, 56, 43, 93, 45, 63, 78]`.

| **Operator** | **Meaning** |
| --- | --- |
| `==` / `!=` | equal / not equal |
| `<` / `>` | less / greater than |
| `<=` / `>=` | less / greater or equal |
- `in` / `nin`, regex and other extras depend on the engine; fall back to `||`, e.g. `?(@ == 40 || @ == 43)`.
- Filter objects by a property, then pick a field from the match:

``` text
$.car.wheels[?(@.location == 'rear-right')].model
```

Result: `["X236DEM"]`.

### Practice

KodeKloud's JSONPath quiz ([https://kodekloud.com/p/json-path-quiz](https://kodekloud.com/p/json-path-quiz)) shows source data and expected output; type a query and it is evaluated live until the result matches. "Show Solution" reveals the answer.

## Sources
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/General-Prerequisites/YAML](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/General-Prerequisites/YAML)
- [https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/General-Prerequisites/JSON-JSONPath](https://notes.kodekloud.com/docs/DevOps-Pre-Requisite-Course/General-Prerequisites/JSON-JSONPath)
- YAML specification: [https://yaml.org/](https://yaml.org/)
- JSONPath implementation (Java): [https://github.com/json-path/JsonPath](https://github.com/json-path/JsonPath)
