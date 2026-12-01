def generate_assets():
    """Generate CSS and JavaScript for the website - reads from static assets."""
    # Read the complete CSS from static assets
    with open('/opt/data/andreasstehmann-links/assets/style.css', 'r', encoding='utf-8') as f:
        css = f.read()

    # Read the complete JS from static assets
    with open('/opt/data/andreasstehmann-links/assets/main.js', 'r', encoding='utf-8') as f:
        js = f.read()

    return css, js