import io



def register(bot, services):
    export_service = services["export_service"]

    @bot.message_handler(commands=["export_data"])
    def cmd_export(m):
        try:
            parts = m.text.split()
            fmt = (parts[1].lower() if len(parts) >= 2 else "csv")

            if fmt not in ("csv", "json"):
                bot.send_message(m.chat.id, "Формат: /export_data csv или /export_data json")
                return

            if fmt == "csv":
                filename, data = export_service.export_csv_bytes(m.from_user.id)
            else:
                filename, data = export_service.export_json_bytes(m.from_user.id)

            bio = io.BytesIO(data)
            bio.name = filename
            bio.seek(0)

            bot.send_document(m.chat.id, bio, caption=f"✅ Экспорт: {filename}")

        except Exception as e:
            bot.send_message(m.chat.id, "❌ " + str(e))
