import flet as ft
import requests

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL_TEMPLATE = "https://www.jma.go.jp/bosai/forecast/data/forecast/{code}.json"


def main(page: ft.Page):
    page.title = "気象庁 天気予報アプリ"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.window.width = 1000
    page.window.height = 700
    page.padding = 20

    try:
        area_data = requests.get(AREA_URL).json()
        centers = area_data.get("centers", {})
        offices = area_data.get("offices", {})
    except Exception as e:
        page.add(ft.Text(f"地域リストの取得に失敗しました: {e}", color=ft.Colors.RED))
        return

    selected_area_title = ft.Text(
        "左のリストから地域を選択してください",
        size=24,
        weight=ft.FontWeight.BOLD,
    )
    forecast_cards = ft.ResponsiveRow(spacing=15, run_spacing=15)

    def load_forecast(code: str, name: str):
        selected_area_title.value = f"{name} の天気予報"
        forecast_cards.controls.clear()
        forecast_cards.controls.append(ft.ProgressRing())
        page.update()

        try:
            url = FORECAST_URL_TEMPLATE.format(code=code)
            forecast_data = requests.get(url).json()

            time_series = forecast_data[0]["timeSeries"][0]
            dates = time_series["timeDefines"]
            area_info = time_series["areas"][0]
            weathers = area_info["weathers"]
            weather_codes = area_info["weatherCodes"]

            forecast_cards.controls.clear()

            for i in range(len(dates)):
                date_str = dates[i][:10]
                weather_text = weathers[i].replace(" ", " ")
                w_code = weather_codes[i]
                icon_src = f"{w_code}.svg"

                card = ft.Container(
                    col={"xs": 12, "sm": 6, "md": 4},
                    padding=15,
                    bgcolor=ft.Colors.BLUE_50,
                    border_radius=12,
                    border=ft.Border.all(1, ft.Colors.BLUE_200),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=10,
                        controls=[
                            ft.Text(date_str, size=16, weight=ft.FontWeight.BOLD),
                            ft.Image(
                                src=icon_src,
                                width=80,
                                height=80,
                                fit=ft.BoxFit.CONTAIN,
                                error_content=ft.Text(f"コード: {w_code}"),
                            ),
                            ft.Text(
                                weather_text,
                                size=14,
                                text_align=ft.TextAlign.CENTER,
                            ),
                        ],
                    ),
                )
                forecast_cards.controls.append(card)

        except Exception as e:
            forecast_cards.controls.clear()
            forecast_cards.controls.append(
                ft.Text(f"天気情報の取得に失敗しました: {e}", color=ft.Colors.RED)
            )

        page.update()

    region_tiles = []
    for center_code, center_info in centers.items():
        office_items = []
        for office_code in center_info.get("children", []):
            if office_code in offices:
                office_name = offices[office_code]["name"]
                office_items.append(
                    ft.ListTile(
                        title=ft.Text(office_name),
                        on_click=lambda e, c=office_code, n=office_name: load_forecast(c, n),
                    )
                )

        if office_items:
            region_tiles.append(
                ft.ExpansionTile(
                    title=ft.Text(center_info["name"], weight=ft.FontWeight.BOLD),
                    controls=office_items,
                )
            )

    sidebar = ft.Container(
        width=280,
        bgcolor=ft.Colors.GREY_100,
        border_radius=10,
        padding=10,
        content=ft.ListView(controls=region_tiles, expand=True),
    )

    main_content = ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            controls=[
                selected_area_title,
                ft.Divider(),
                forecast_cards,
            ],
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    page.add(
        ft.Row(
            controls=[sidebar, main_content],
            expand=True,
        )
    )


ft.run(main, assets_dir="assets")