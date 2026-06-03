from .start import start_handler

from .admin import (
    add_seller_handler,
    add_sellers_handler,
    remove_seller_handler,

    stats_handler,

    set_chance_handler,
    chance_handler,

    set_prize_handler,
    add_prize_handler,
    prizes_handler,

    registrations_today_handler,
    registrations_all_handler,
)

from .seller import (
    make_code_handler,
    make_codes_handler,
)

from .customer import (
    customer_code_handler,
    check_subscription_handler,
    play_handler,
)