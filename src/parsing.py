from .models import Zone, Connection


class MapParser:
    def __init__(
        self,
        file_path: str,
    ):
        self.file_path = file_path
        self.nb_drones: int | None = None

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
                self.parse_zone(line, line_number, "normal")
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
        pass

    def parse_connection(
        self,
        line: str,
        line_number: int
    ) -> None:
        pass
