from IPython.display import display, clear_output, HTML
import html
import ipywidgets as widgets
import matplotlib.pyplot as plt


def build_html_tree(data, title="root"):
    # 1. Definimos o CSS uma única vez (usamos uma classe chamada 'json-key')
    css_style = """
    <style>
        .container {
            font-family: 'Segoe UI', sans-serif; 
            font-size: 15px!important; 

            margin-left: 5px;
            padding-left: 10px;

            line-height: 1.6; 
            list-style: none; 
            display: block;
            border-left: 1px solid rgba(87, 96, 111, 0.2);
        }
        .key {
            color: #57606f; 
        }
        .key_with_items {
            cursor: pointer;
        }
        .key_with_items:hover {
            opacity: 0.5 !important;
        }
        .value{
            color: #27ae60; 
            font-weight: 500; 
            margin-left: 5px;
        }
        details[open]>.key_with_items>.count {
            display: none;

        }

    </style>
    """

    def build_inner(curr_data, title):

        g_html = ""

        # CASO 1: DICIONÁRIO
        if isinstance(curr_data, dict):
            if len(curr_data.keys()) > 0:
                g_html += f"<details open class='container'><summary class='key key_with_items'>{title} <b class='count'>{{{len(curr_data.keys())}}}</b></summary>"
                for key, value in curr_data.items():
                    g_html += build_inner(value, title=key)
                g_html += "</details>"

        elif isinstance(curr_data, list):
            if len(curr_data) > 0:
                g_html += f"<details open class='container'><summary class='key key_with_items'>{title} <b class='count'>[{len(curr_data)}]</b></summary>"
                for i, item in enumerate(curr_data):
                    g_html += build_inner(item, title=f"#{i}")
                g_html += "</details>"

        else:
            g_html += f"<div class='container'><span class='key'>{title}:</span><span class='value'>'{html.escape(str(curr_data))}'</span></div>"

        return g_html

    # Retorna o CSS + o conteúdo da árvore
    g_html_output = css_style + build_inner(data, title)

    return HTML(g_html_output)


def plot_profile(points, title="Perfil da Moldura"):
    """
    Desenha o perfil baseado em uma lista de tuplas [(x1, y1), (x2, y2), ...]
    """
    if not points:
        print("Lista de pontos vazia.")
        return

    # Extrai coordenadas usando descompactação (zip) e fecha o polígono
    # O zip(*points) separa [(1,2), (3,4)] em (1,3) e (2,4)
    x, y = zip(*points)

    # Converte para lista para poder adicionar o ponto inicial ao final (fechar o desenho)
    x = list(x) + [x[0]]
    y = list(y) + [y[0]]

    plt.figure(figsize=(8, 6))

    # Desenha a linha e o preenchimento
    plt.plot(
        x, y, marker="o", markersize=4, linestyle="-", color="#2c3e50", label="Contorno"
    )
    plt.fill(x, y, alpha=0.2, color="#3498db", label="Sólido")

    # Configurações de exibição
    plt.gca().set_aspect("equal", adjustable="box")
    plt.grid(True, which="both", linestyle="--", alpha=0.5)
    plt.axhline(0, color="black", linewidth=1)
    plt.axvline(0, color="black", linewidth=1)

    plt.title(title)
    plt.xlabel("Cm (X)")
    plt.ylabel("Cm (Y)")
    plt.legend()

    plt.show()


def slide_viewer(n_slides: int, render_fn):
    """
    Visualizador de slides interativo no Jupyter.

    Parameters
    ----------
    render_fn : Callable[[int], None]
        Função que renderiza o slide. Recebe o índice atual.
    n_slides : int
        Número total de slides.
    """

    # NOTE: deixa o backgound do ipywidget transparente
    display(
        HTML("""
        <style>
        /* Overwrite hardcoded white background by VS Code for ipywidgets */
        .cell-output-ipywidget-background {
            background-color: transparent !important;
        }

        /* Set widget foreground text and color to VS Code dark theme color */
        :root {
            --jp-widgets-color: var(--vscode-editor-foreground);
            --jp-widgets-font-size: var(--vscode-editor-font-size);
        }
        </style>
        """)
    )

    state = {"index": 0}

    btn_left = widgets.Button(description="⬅ Left")
    btn_right = widgets.Button(description="Right ➡")

    select = widgets.Dropdown(
        options=list(range(n_slides)),
        value=0,
        layout=widgets.Layout(width="120px"),
    )

    output = widgets.Output()

    def render():
        with output:
            clear_output(wait=True)
            render_fn(state["index"])

    def update_select():
        select.value = state["index"]

    def on_left(_):
        if state["index"] > 0:
            state["index"] -= 1
            update_select()
            render()

    def on_right(_):
        if state["index"] < n_slides - 1:
            state["index"] += 1
            update_select()
            render()

    def on_select(change):
        if change["name"] == "value":
            state["index"] = change["new"]
            render()

    btn_left.on_click(on_left)
    btn_right.on_click(on_right)
    select.observe(on_select)

    controls = widgets.HBox([btn_left, select, btn_right])
    layout = widgets.VBox([controls, output])

    render()

    display(layout)
