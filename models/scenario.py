class Scenario:
    def __init__(self, id=None, name="", source_path="", target_path="",
                 schedule_date=None, schedule_time=None,
                 filter_recent=False, filter_name_pattern="",
                 filter_extension="", password="", versioning=True,
                 sources=None,
                 repeat_unit=None, repeat_interval=0, next_run=None,
                 last_success_run=None,
                 version_limit=0,
                 overwrite=False):
        self.id = id
        self.name = name
        self.source_path = source_path
        self.target_path = target_path
        self.schedule_date = schedule_date
        self.schedule_time = schedule_time
        self.filter_recent = filter_recent
        self.filter_name_pattern = filter_name_pattern
        self.filter_extension = filter_extension
        self.password = password
        self.versioning = versioning

        if sources is None:
            self.sources = [source_path] if source_path else []
        else:
            self.sources = sources

        self.repeat_unit = repeat_unit
        self.repeat_interval = repeat_interval
        self.next_run = next_run
        self.last_success_run = last_success_run
        self.version_limit = version_limit
        self.overwrite = overwrite