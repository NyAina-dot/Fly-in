"""Parse command-line arguments and simulation map files."""

import argparse
from .models import Zone, Connection


class ArgumentsParser:
    """Parse command-line options for the application."""

    def parse_args(self) -> argparse.Namespace:
        """Return the parsed command-line arguments."""
        parser = argparse.ArgumentParser(
            description="Fly-in - Drone Simulation",
        )

        parser.add_argument(
            "--map",
            help="Path to the map file",
        )

        return parser.parse_args()


class MapParser:
    """Parse and validate the map file format."""

    def __init__(
        self,
        file_path: str,
    ) -> None:
        """Initialize an empty parser for a map file."""
        self.file_path = file_path
        self.nb_drones: int | None = None
        self.start_hub: Zone | None = None
        self.end_hub: Zone | None = None
        self.zones: dict[str, Zone] = {}
        self.connections: list[Connection] = []

    def load_map_file(self) -> str:
        """Read and return the map file contents."""
        with open(self.file_path, "r", encoding="utf-8") as file:
            return file.read()

    def parse_map(self, data: str) -> None:
        """Parse map instructions and populate zones and connections."""
        has_instruction = False

        for line_number, line in enumerate(data.splitlines(), start=1):
            line = line.strip()

            if not line or line.startswith("#"):
                continue

            if not has_instruction:
                has_instruction = True
                if not line.startswith("nb_drones:"):
                    raise ValueError(
                        f"Line {line_number}: nb_drones must be "
                        "the first instruction"
                    )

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

        if not has_instruction:
            raise ValueError("Missing nb_drones")

        if self.start_hub is None:
            raise ValueError("Missing start_hub")

        if self.end_hub is None:
            raise ValueError("Missing end_hub")

    def parse_nb_drones(
        self,
        line: str,
        line_number: int
    ) -> None:
        """Parse and validate the drone-count instruction."""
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
        """Parse a zone declaration and add it to the map."""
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

        if "-" in name:
            raise ValueError(f"Line {line_number}: invalid zone name")

        try:
            x = int(x_str)
            y = int(y_str)
        except ValueError:
            raise ValueError(
                f"Line {line_number}: coordinates must be valid integers"
            ) from None

        metadata = parts[3] if len(parts) == 4 else None

        metadata_dict = self._parse_zone_metadata(
            metadata, line_number, zone_type
        )

        color = metadata_dict["color"]
        capacity = metadata_dict["max_drones"]
        zone_metadata_type = metadata_dict["zone"]

        if not isinstance(color, str):
            raise ValueError(f"Line {line_number}: invalid color")

        if not isinstance(capacity, int):
            raise ValueError(f"Line {line_number}: invalid max_drones")

        if not isinstance(zone_metadata_type, str):
            raise ValueError(f"Line {line_number}: invalid zone type")

        if name in self.zones:
            raise ValueError(
                f"Line {line_number}: duplicate zone name '{name}'"
            )

        zone = Zone(
            name=name,
            coord=(x, y),
            color=color,
            capacity=capacity,
            zone_type=zone_metadata_type
        )
        if zone_type == "start":
            self.start_hub = zone
        elif zone_type == "end":
            self.end_hub = zone

        self.zones[name] = zone

    def parse_connection(
        self,
        line: str,
        line_number: int
    ) -> None:
        """Parse a connection declaration and attach it to both zones."""
        if self.nb_drones is None:
            raise ValueError(
                f"Line {line_number}: Missing nb_drones instruction"
            )

        content = line.partition(":")[2].strip()
        parts = content.split()

        if not parts or parts[0].startswith("["):
            raise ValueError(
                f"Line {line_number}: "
                "connection must contain two zone names separated by '-'"
            )

        if len(parts) > 2:
            raise ValueError(
                f"Line {line_number}: invalid connection format"
            )

        zone_names = parts[0].split("-")

        if len(zone_names) != 2 or not all(zone_names):
            raise ValueError(
                f"Line {line_number}: "
                "connection must contain two zone names separated by '-'"
            )

        zone1_name, zone2_name = zone_names

        if zone1_name not in self.zones:
            raise ValueError(
                f"Line {line_number}: unknown zone '{zone1_name}'"
            )

        if zone2_name not in self.zones:
            raise ValueError(
                f"Line {line_number}: unknown zone '{zone2_name}'"
            )

        if zone1_name == zone2_name:
            raise ValueError(
                f"Line {line_number}: a zone cannot connect to itself"
            )

        metadata = parts[1] if len(parts) == 2 else None

        for connection in self.connections:
            if (
                (connection.connected_zones[0].name == zone1_name and
                 connection.connected_zones[1].name == zone2_name) or
                (connection.connected_zones[0].name == zone2_name and
                 connection.connected_zones[1].name == zone1_name)
            ):
                raise ValueError(
                    f"Line {line_number}: duplicate connection "
                    f"between '{zone1_name}' and '{zone2_name}'"
                )

        zone1 = self.zones[zone1_name]
        zone2 = self.zones[zone2_name]

        created_connection = Connection(
            (zone1, zone2),
            self._parse_connection_metadata(metadata, line_number)
        )

        self.connections.append(created_connection)
        zone1.add_connection(created_connection)
        zone2.add_connection(created_connection)

    def _parse_zone_metadata(
        self,
        metadata: str | None,
        line_number: int,
        zone_type: str
    ) -> dict[str, str | int]:

        metadata_dict: dict[str, str | int] = {
            "zone": "normal",
            "color": "none",
            "max_drones": 1
        }
        is_seen: set[str] = set()

        if metadata is None:
            return metadata_dict

        if not metadata.startswith("[") or not metadata.endswith("]"):
            raise ValueError(
                f"Line {line_number}: metadata must be enclosed in brackets"
            )

        metadata_str = metadata[1:-1].strip()
        metadata_parts = metadata_str.split()

        if not metadata_parts:
            raise ValueError(
                f"Line {line_number}: empty zone metadata"
            )

        for data in metadata_parts:
            if data.count("=") != 1:
                raise ValueError(
                    f"Line {line_number}: invalid metadata format"
                )

            key, _, value = data.partition("=")

            if not key or not value:
                raise ValueError(
                    f"Line {line_number}: invalid metadata format"
                )

            if key not in ("zone", "color", "max_drones"):
                raise ValueError(
                    f"Line {line_number}: unknown metadata key '{key}'"
                )

            if key in is_seen:
                raise ValueError(
                    f"Line {line_number}: duplicate metadata key '{key}'"
                )

            is_seen.add(key)

            if key == "max_drones":
                if zone_type in ("start", "end"):
                    continue

                if not value.isascii() or not value.isdigit():
                    raise ValueError(
                        f"Line {line_number}: max_drones must be a positive "
                        "integer"
                    )

                max_drones = int(value)

                if max_drones <= 0:
                    raise ValueError(
                        f"Line {line_number}: max_drones must be greater "
                        "than zero"
                    )

                metadata_dict[key] = max_drones

            elif key == "zone":
                if value not in (
                    "normal", "blocked", "restricted", "priority"
                ):
                    raise ValueError(
                        f"Line {line_number}: invalid zone type '{value}'"
                    )

                metadata_dict[key] = value

            elif key == "color":
                metadata_dict[key] = value

        return metadata_dict

    def _parse_connection_metadata(
        self,
        metadata: str | None,
        line_number: int
    ) -> int:

        if metadata is None:
            return 1

        if not metadata.startswith("[") or not metadata.endswith("]"):
            raise ValueError(
                f"Line {line_number}: metadata must be enclosed in brackets"
            )

        metadata_str = metadata[1:-1].strip()
        metadata_parts = metadata_str.split()

        if len(metadata_parts) != 1:
            raise ValueError(
                f"Line {line_number}: "
                "connection metadata must contain only max_link_capacity"
            )

        data = metadata_parts[0]

        if "=" not in data:
            raise ValueError(
                f"Line {line_number}: invalid connection metadata format"
            )

        key, _, value = data.partition("=")

        if key != "max_link_capacity":
            raise ValueError(
                f"Line {line_number}: unknown connection metadata key '{key}'"
            )

        if not value.isascii() or not value.isdigit():
            raise ValueError(
                f"Line {line_number}: max_link_capacity must be a positive "
                "integer"
            )

        max_link_capacity = int(value)

        if max_link_capacity <= 0:
            raise ValueError(
                f"Line {line_number}: max_link_capacity must be greater "
                "than zero"
            )

        return max_link_capacity
