class Config:

    # When True, titles longer than TITLE_MAX_LENGTH are split into multiple
    # rows with sequential hierarchy numbers (e.g. 1.1.1.1.20, 1.1.1.1.21).
    # When False, one row per path (previous behavior).
    SPLIT_LONG_TITLES = False

    TITLE_MAX_LENGTH = 255

    LEVEL_COLUMNS = {
        "L1(Syngenta Stream)": "L1",
        "L2 (Process Area)": "L2",
        "L3 (Business Area)": "L3",
        "L4 (Processes)": "L4",
        "L5(Scenarios)": "L5"
    }