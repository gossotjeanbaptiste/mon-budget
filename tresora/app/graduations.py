def graduations(pas, bas, haut, y):
    n = round((haut - bas) / pas)
    return [{"y": y(v), "txt": f"{v:,.0f} €".replace(",", " ").replace("-", "−")} for v in [bas + pas * k for k in range(n + 1)]]
