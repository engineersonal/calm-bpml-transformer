import pandas as pd
import re


class HierarchyTransformer:

    MAX_LEVEL = 5

    def __init__(self, logger, split_long_titles=False, title_max_length=255):
        self.logger = logger
        self.split_long_titles = split_long_titles
        self.title_max_length = title_max_length

    def _split_title_into_chunks(self, text: str) -> list:
        """Split title into chunks of at most title_max_length chars, at word boundaries.
        Each chunk is stripped of trailing commas. Returns a list of strings."""
        max_len = self.title_max_length
        if not text or len(text) <= max_len:
            cleaned = (text or "").strip().rstrip(",")
            return [cleaned] if cleaned else []
        chunks = []
        remaining = text.strip()
        while remaining:
            if len(remaining) <= max_len:
                chunks.append(remaining.rstrip(", "))
                break
            chunk = remaining[:max_len]
            last_space = chunk.rfind(" ")
            if last_space > max_len // 2:
                chunk = chunk[:last_space]
                remaining = remaining[last_space + 1 :].lstrip()
            else:
                remaining = remaining[max_len:].lstrip()
            chunks.append(chunk.rstrip(", "))
        return chunks

    def _extract_title_prefix(self, first_chunk: str) -> str | None:
        """Extract descriptive title from first chunk (text before the number list).
        Matches up to but not including space + 3–4 digits. Returns None if not found."""
        if not first_chunk:
            return None
        m = re.match(r"^(.+?)\s+\d{3,4}(?:,|$)", first_chunk.strip())
        return m.group(1).strip() if m else None

    def _normalize_title(self, text):

        if pd.isna(text):
            return None

        text = str(text).strip()

        # Replace & with 'and'
        text = text.replace("&", "and")

        # Normalize hyphens
        text = text.replace("-", " ")

        # Remove trailing punctuation
        text = re.sub(r"[.,;:!?]+$", "", text)

        # Remove extra spaces
        text = re.sub(r"\s+", " ", text)

        # Convert to Title Case
        text = text.title()

        return text

    def transform(self, df: pd.DataFrame):

        result_rows = []
        node_map = {}
        child_counters = {}

        for _, row in df.iterrows():

            parent_path = ""
            parent_hierarchy = ""

            for level in range(1, self.MAX_LEVEL + 1):

                col = f"L{level}"
                value = self._normalize_title(row[col])

                if not value:
                    continue

                current_path = (
                    f"{parent_path}|{value}" if parent_path else value
                )

                if current_path not in node_map:

                    if self.split_long_titles:
                        chunks = self._split_title_into_chunks(value)
                        title_prefix = (
                            self._extract_title_prefix(chunks[0])
                            if len(chunks) > 1
                            else None
                        )
                        first_hierarchy_number = None
                        for i, chunk in enumerate(chunks):
                            if parent_hierarchy == "":
                                child_counters.setdefault("root", 0)
                                child_counters["root"] += 1
                                hierarchy_number = str(child_counters["root"])
                            else:
                                child_counters.setdefault(parent_hierarchy, 0)
                                child_counters[parent_hierarchy] += 1
                                hierarchy_number = (
                                    f"{parent_hierarchy}."
                                    f"{child_counters[parent_hierarchy]}"
                                )
                            if first_hierarchy_number is None:
                                first_hierarchy_number = hierarchy_number
                            display_title = chunk
                            if i > 0 and title_prefix:
                                display_title = f"{title_prefix} {chunk}"
                            result_rows.append({
                                "Hierarchy": hierarchy_number,
                                "Title": display_title,
                                "Description": "",
                                "External Reference Name": "",
                                "External Reference ID": "",
                                "External Reference URL": ""
                            })
                        node_map[current_path] = first_hierarchy_number
                    else:
                        # Previous behavior: one row per path
                        if parent_hierarchy == "":
                            child_counters.setdefault("root", 0)
                            child_counters["root"] += 1
                            hierarchy_number = str(child_counters["root"])
                        else:
                            child_counters.setdefault(parent_hierarchy, 0)
                            child_counters[parent_hierarchy] += 1
                            hierarchy_number = (
                                f"{parent_hierarchy}."
                                f"{child_counters[parent_hierarchy]}"
                            )
                        node_map[current_path] = hierarchy_number
                        result_rows.append({
                            "Hierarchy": hierarchy_number,
                            "Title": value,
                            "Description": "",
                            "External Reference Name": "",
                            "External Reference ID": "",
                            "External Reference URL": ""
                        })

                parent_path = current_path
                parent_hierarchy = node_map[current_path]

        result_df = pd.DataFrame(result_rows)

        result_df = result_df.sort_values(
            by="Hierarchy",
            key=lambda x: x.map(lambda v: [int(p) for p in v.split(".")])
        )

        self.logger.info("Hierarchy generation completed successfully.")

        return result_df