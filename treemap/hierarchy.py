"""Convert a scan tree to a hierarchy and build the Node tree."""


def sum_tree(t):
    return t if isinstance(t, int) else sum(sum_tree(v) for v in t.values())


def to_hierarchy(tree, name):
    if isinstance(tree, int):
        return {'name': name, 'value': tree}
    children = [
        to_hierarchy(v, k)
        for k, v in sorted(tree.items(), key=lambda x: -sum_tree(x[1]))
    ]
    return {'name': name, 'children': children} if children else {'name': name, 'value': 0}


def collapse_singles(node):
    if 'children' not in node:
        return node
    node['children'] = [collapse_singles(c) for c in node['children']]
    if len(node['children']) == 1 and 'children' in node['children'][0]:
        child = node['children'][0]
        node['name'] += '/' + child['name']
        node['children'] = child['children']
        return collapse_singles(node)
    return node


class Node:
    __slots__ = ('name', 'children', 'parent', 'depth', 'value',
                 'x0', 'y0', 'x1', 'y1')

    def __init__(self, data, parent=None, depth=0):
        self.name = data.get('name', '')
        self.parent = parent
        self.depth = depth
        self.x0 = self.y0 = self.x1 = self.y1 = 0.0
        if 'children' in data and data['children']:
            self.children = [Node(c, self, depth + 1) for c in data['children']]
            self.value = sum(c.value for c in self.children)
        else:
            self.children = None
            self.value = data.get('value', 0)

    @property
    def is_leaf(self):
        return self.children is None

    @property
    def color_index(self):
        n = self
        while n and n.depth > 1:
            n = n.parent
        if not n or not n.parent or not n.parent.children:
            return 0
        return n.parent.children.index(n)
