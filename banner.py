"""
Create the graph of nodes and edges that fills the home page banner
(images/banner.svg) using graphviz and the Guest Group colors.

"""
import os
from math import dist
from random import Random
from graphviz import Graph
from scipy.spatial import Delaunay
from thermosteam.utils import GG_colors

__all__ = ('create_banner',)

def create_banner(
        layout='top down', seed=2, number_of_nodes=85, extra_edges=0.3,
        columns=24, rows=5, width=160, height=24.5, file=None,
    ):
    """
    Create the graph of nodes and edges that fills the home page banner.
    The graph is always in one piece and has no nodes without edges.
    Every node has at least one edge of its color.

    Parameters
    ----------
    layout : str, optional
        How nodes are placed and which nodes may be connected:

        * 'top down': Rows of nodes, each connected to the row below.
        * 'grid': Square grid with diagonals.
        * 'honeycomb': Triangular grid.
        * 'organic': Random nodes connected to the nodes around them.
        * 'clusters': Random nodes gathered in clumps.

    seed : int, optional
        Seed of the random number generator. Each seed gives a different graph.
    number_of_nodes : int, optional
        Number of nodes in the graph.
    extra_edges : float, optional
        Probability of adding each edge that is not needed to keep the graph
        in one piece. More extra edges make the graph more interconnected.
    columns : int, optional
        Number of nodes that fit across the graph.
    rows : int, optional
        Number of nodes that fit from top to bottom.
    width : float, optional
        Width of the graph [rem]. The banner shows the center of the graph.
    height : float, optional
        Height of the graph [rem].
    file : str, optional
        Path of the SVG file. Defaults to images/banner.svg.

    Examples
    --------
    Create the banner of the website (the default options):

    >>> create_banner()

    Try another layout with more connections:

    >>> create_banner('organic', seed=4, extra_edges=0.5)

    """
    random = Random(seed)
    colors = {color.ID: color.HEX for color in GG_colors}
    colors['green'] = '#56c65a' # Softer than the Guest Group green
    colors = list(colors.values())

    # Positions of all possible nodes and the links between them
    lattice = [(i, j) for i in range(columns) for j in range(rows)]
    if layout == 'top down':
        positions = {(i, j): (i, j) for i, j in lattice}
        links = [((i, j), (i + k, j + 1)) for i, j in lattice for k in (-1, 0, 1)]
    elif layout == 'grid':
        positions = {(i, j): (i, j) for i, j in lattice}
        links = []
        for i, j in lattice:
            right = (i + 1, j)
            below = (i, j + 1)
            diagonal = ((i, j), (i + 1, j + 1)) if random.random() < 0.5 else (right, below)
            links += [((i, j), right), ((i, j), below), diagonal]
    elif layout == 'honeycomb':
        positions = {(i, j): (i + 0.5 * (j % 2), 0.866 * j) for i, j in lattice}
        links = [
            ((i, j), other) for i, j in lattice
            for other in [(i + 1, j), (i + j % 2, j + 1), (i + j % 2 - 1, j + 1)]
        ]
    elif layout in ('organic', 'clusters'):
        centers = [(random.uniform(0, columns), random.uniform(0, rows - 1)) for i in range(9)]
        points = []
        while len(points) < 1.15 * number_of_nodes:
            if layout == 'clusters':
                x, y = random.choice(centers)
                point = (random.gauss(x, 2.6), random.gauss(y, 1.3))
            else:
                point = (random.uniform(0, columns), random.uniform(0, rows - 1))
            inside = 0 <= point[0] <= columns and 0 <= point[1] <= rows - 1
            if inside and all(dist(point, other) > 0.6 for other in points):
                points.append(point)
        positions = dict(enumerate(points))
        links = [
            (int(a), int(b)) for triangle in Delaunay(points).simplices
            for a, b in zip(triangle, triangle[[1, 2, 0]])
        ]
    else:
        raise ValueError(
            f"layout must be 'top down', 'grid', 'honeycomb', 'organic', or 'clusters', not {layout!r}"
        )
    neighbors = {node: [] for node in positions}
    for a, b in links:
        if a in positions and b in positions and b not in neighbors[a]:
            neighbors[a].append(b)
            neighbors[b].append(a)
    links = [(a, b) for a in positions for b in neighbors[a] if a < b]

    # A random spanning tree that prefers short links keeps the graph in one piece.
    lengths = {(a, b): dist(positions[a], positions[b]) for a, b in links}
    weights = {link: length * random.uniform(0.5, 1.5) for link, length in lengths.items()}
    # Each edge takes the color of one of its nodes, its owner. Every node owns
    # the edge that connected it to the tree, so it has an edge of its color.
    nodes = [random.choice(list(positions))]
    edges = []
    owners = {}
    while len(nodes) < len(positions):
        a, b = edge = min([(a, b) for a, b in links if (a in nodes) != (b in nodes)], key=weights.get)
        owner = b if a in nodes else a
        nodes.append(owner)
        edges.append(edge)
        owners[edge] = owner

    # Removing nodes with only one edge makes the graph sparse without splitting it.
    while len(nodes) > number_of_nodes:
        leaves = [node for node in nodes if sum(node in edge for edge in edges) == 1]
        leaf = random.choice(leaves)
        nodes.remove(leaf)
        edges = [edge for edge in edges if leaf not in edge]
    root, = [node for node in nodes if node not in [owners[edge] for edge in edges]]

    # Extra edges interconnect the graph; long links are left out.
    for a, b in links:
        if a in nodes and b in nodes and (a, b) not in edges and lengths[a, b] < 2 and random.random() < extra_edges:
            edges.append((a, b))
            owners[a, b] = a
    node_colors = {node: random.choice(colors) for node in nodes}

    # The root of the tree owns no edge, so it takes the color of a neighbor.
    neighbor = next(owners[edge] for edge in edges if root in edge)
    node_colors[root] = node_colors[neighbor]

    graph = Graph(
        engine='dot' if layout == 'top down' else 'neato',
        graph_attr=dict(
            bgcolor='transparent',
            ratio='fill',
            size=f'{width * 16 / 72},{height * 16 / 72}!', # 16 px per rem, 72 points per inch
            outputorder='edgesfirst',
            splines='line',
        ),
        node_attr=dict(shape='circle', style='filled', label='', fixedsize='true', width='0.15'),
        edge_attr=dict(penwidth='1.5'),
    )
    for node, color in node_colors.items():
        graph.node(str(node), fillcolor=color, color=color)
    if layout == 'top down':
        # Graphviz arranges the rows; edges go from the top node to the bottom node.
        for edge in edges:
            top, bottom = sorted(edge, key=lambda node: node[1])
            graph.edge(str(top), str(bottom), color=node_colors[owners[edge]])
    else:
        # Graphviz lays out all possible nodes and links so that the graph
        # keeps its shape, but only the nodes and edges of the graph are drawn.
        for node, (x, y) in positions.items():
            if node in nodes:
                graph.node(str(node), pos=f'{x},{-y}')
            else:
                graph.node(str(node), pos=f'{x},{-y}', style='invis')
        for a, b in links:
            length = str(lengths[a, b] * random.uniform(0.85, 1.15))
            if (a, b) in edges:
                graph.edge(str(a), str(b), len=length, color=node_colors[owners[a, b]])
            else:
                graph.edge(str(a), str(b), len=length, style='invis')

    if file is None:
        folder = os.path.dirname(os.path.abspath(__file__))
        file = os.path.join(folder, 'images', 'banner.svg')
    with open(file, 'wb') as f:
        f.write(graph.pipe(format='svg'))

if __name__ == '__main__':
    create_banner('honeycomb')
