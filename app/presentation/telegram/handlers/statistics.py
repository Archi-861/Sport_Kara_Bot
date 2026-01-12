from app.presentation.telegram.parsing.command_parser import parse_statistics
from app.presentation.telegram.formatters import format_statistics_compare


def register(bot, services):
    stats_service = services["statistics_service"]

    @bot.message_handler(commands=["statistics"])
    def cmd_statistics(m):
        try:
            args = parse_statistics(m.text)

            payload = stats_service.get_stats_with_compare(
                m.from_user.id, args.period, args.activity
            )

            bot.send_message(m.chat.id, format_statistics_compare(payload))

        except Exception as e:
            bot.send_message(
                m.chat.id,
                "❌ " + str(e) + "\n"
                                "Примеры:\n"
                                "/statistics\n"
                                "/statistics неделя\n"
                                "/statistics месяц\n"
                                "/statistics неделя бег"
            )
