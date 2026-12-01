from .models import Zone, Connection


class MapParser:
    def __init__(
        self,
        file_path: str,
    ):
        self.file_path = file_path
        self.nb_drones: int | None = None
        self.start_hub: Zone | None = None
        self.end_hub: Zone | None = None

    def load_map_file(self) -> str:
        with open(self.file_path, "r", encoding="utf-8") as file:
            return file.read()

    def parse_map(self, data: str) -> None:
        for line_number, line in enumerate(data.splitlines(), start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if line.startswith("nb_drones:"):
                self.parse_nb_drones(line, line_number)
            elif line.startswith("start_hub:"):
                self.parse_zone(line, line_number, "start")
            elif line.startswith("end_hub:"):
                self.parse_zone(line, line_number, "end")
            elif line.startswith("hub:"):
                self.parse_zone(line, line_number, "hub")
            elif line.startswith("connection:"):
                self.parse_connection(line, line_number)
            else:
                raise ValueError(f"Line {line_number}: unknown instruction")

    def parse_nb_drones(
        self,
        line: str,
        line_number: int
    ) -> None:
        if self.nb_drones is not None:
            raise ValueError(f"Line {line_number}: duplicate nb_drones")

        value = line.partition(":")[2].strip()

        if not value.isascii() or not value.isdigit():
            raise ValueError(
                f"Line {line_number}: nb_drones must be a positive integer"
            )

        nb_drones = int(value)

        if nb_drones <= 0:
            raise ValueError(
                f"Line {line_number}: nb_drones must be greater than zero"
            )
        self.nb_drones = nb_drones

    def parse_zone(
        self,
        line: str,
        line_number: int,
        zone_type: str
    ) -> None:
        if self.nb_drones is None:
            raise ValueError(
                f"Line {line_number}: nb_drones must be defined before zones"
            )

        if zone_type not in ("start", "end", "hub"):
            raise ValueError(
                f"Line {line_number}: invalid zone declaration"
            )

        if zone_type == "start" and self.start_hub is not None:
            raise ValueError(f"Line {line_number}: duplicate start_hub")

        if zone_type == "end" and self.end_hub is not None:
            raise ValueError(f"Line {line_number}: duplicate end_hub")

        content = line.partition(":")[2].strip()
        parts = content.split(maxsplit=3)

        if len(parts) < 3:
            raise ValueError(
                f"Line {line_number}: zone must contain a name "
                "and two integer coordinates"
            )

        name, x_str, y_str = parts[:3]

        if not name or "-" in name:
            raise ValueError(f"Line {line_number}: invalid zone name")

        try:
            x = int(x_str)
            y = int(y_str)
        except ValueError:
            raise ValueError(
                f"Line {line_number}: coordinates must be valid integers"
            ) from None

        metadata = parts[3] if len(parts) == 4 else None



    def parse_connection(
        self,
        line: str,
        line_number: int
    ) -> None:
        pass

    @staticmethod
    def _parse_metadata(
        self,
        metadata: str | None,
        line_number: int,
        zone_type: str
    ) -> dict[str, str | int]:
        pass
