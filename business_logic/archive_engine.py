import os
import pyzipper
import datetime
import tempfile
import shutil

class ArchiveEngine:
    @staticmethod
    def apply_filters(files, base_path, scenario):
        result = []
        incremental = scenario.filter_recent
        last_run = None
        if incremental and scenario.last_success_run:
            try:
                last_run = datetime.datetime.strptime(scenario.last_success_run, "%Y-%m-%d %H:%M:%S")
            except ValueError:
                try:
                    last_run = datetime.datetime.strptime(scenario.last_success_run, "%Y-%m-%d %H:%M")
                except:
                    last_run = None

        for f in files:
            full_path = os.path.join(base_path, f)
            if not os.path.isfile(full_path):
                continue
            if incremental and last_run is not None:
                mtime = os.path.getmtime(full_path)
                if datetime.datetime.fromtimestamp(mtime) <= last_run:
                    continue
            if scenario.filter_name_pattern and scenario.filter_name_pattern not in f:
                continue
            if scenario.filter_extension and not f.endswith(scenario.filter_extension):
                continue
            result.append(f)
        return result

    @staticmethod
    def create_archive(scenario, manual=False, source_override=None, progress_callback=None):
        sources = []
        if manual:
            if not source_override:
                raise ValueError("Не указан источник для ручной архивации")
            sources = [source_override]
        else:
            sources = scenario.sources if scenario.sources else [scenario.source_path]

        for src in sources:
            if not os.path.exists(src):
                raise FileNotFoundError(f"Исходная папка не найдена: {src}")

        target_folder = scenario.target_path
        base_name = f"archive_{scenario.name}" if hasattr(scenario, 'name') else "backup"
        base_name = "".join(c if c.isalnum() or c in "._-" else "_" for c in base_name)
        base_target = os.path.join(target_folder, f"{base_name}.zip")

        # Сбор файлов
        archive_files = {}
        multiple_sources = len(sources) > 1
        for src_path in sources:
            folder_name = os.path.basename(src_path) if multiple_sources else ""
            for root, dirs, files in os.walk(src_path):
                for f in files:
                    full_path = os.path.join(root, f)
                    rel_to_src = os.path.relpath(full_path, src_path)
                    if folder_name:
                        arc_path = os.path.join(folder_name, rel_to_src)
                    else:
                        arc_path = rel_to_src
                    archive_files[arc_path] = full_path

        # Применяем фильтры (если не ручная архивация)
        if not manual and (scenario.filter_recent or scenario.filter_name_pattern or scenario.filter_extension):
            filtered_arc = {}
            for src_path in sources:
                folder_name = os.path.basename(src_path) if multiple_sources else ""
                rel_files = []
                for arc_path, disk_path in archive_files.items():
                    if folder_name and arc_path.startswith(folder_name + os.sep):
                        rel = arc_path[len(folder_name)+1:]
                        rel_files.append((rel, disk_path))
                    elif not folder_name:
                        rel_files.append((arc_path, disk_path))
                filtered = ArchiveEngine.apply_filters([r[0] for r in rel_files], src_path, scenario)
                for rel in filtered:
                    for orig_rel, disk_path in rel_files:
                        if orig_rel == rel:
                            final_arc = os.path.join(folder_name, rel) if folder_name else rel
                            filtered_arc[final_arc] = disk_path
            archive_files = filtered_arc

        # Режим пополнения архива
        if getattr(scenario, 'overwrite', False):
            final_target = base_target
            password = scenario.password if not manual else None
            if os.path.exists(final_target):
                tmp_dir = tempfile.mkdtemp(prefix="archive_update_")
                try:
                    if password:
                        with pyzipper.AESZipFile(final_target, 'r',
                                                encryption=pyzipper.WZ_AES) as zf:
                            zf.setpassword(password.encode('utf-8'))
                            zf.extractall(tmp_dir)
                    else:
                        with pyzipper.ZipFile(final_target, 'r') as zf:
                            zf.extractall(tmp_dir)

                    for arc_path, disk_path in archive_files.items():
                        dest_path = os.path.join(tmp_dir, arc_path)
                        os.makedirs(os.path.dirname(dest_path), exist_ok=True)
                        shutil.copy2(disk_path, dest_path)

                    os.remove(final_target)
                    ArchiveEngine._write_archive(final_target, 
                                                 {os.path.relpath(os.path.join(tmp_dir, f), tmp_dir): os.path.join(tmp_dir, f) 
                                                  for f in os.listdir(tmp_dir)}, 
                                                 password, progress_callback)
                finally:
                    shutil.rmtree(tmp_dir, ignore_errors=True)
                return final_target
            else:
                os.makedirs(os.path.dirname(final_target), exist_ok=True)
                return ArchiveEngine._write_archive(final_target, archive_files, password, progress_callback)

        # Версионирование
        if not manual and scenario.versioning:
            base, ext = os.path.splitext(base_target)
            if not ext:
                ext = '.zip'
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            final_target = f"{base}_{timestamp}{ext}"
        else:
            final_target = base_target

        os.makedirs(os.path.dirname(final_target), exist_ok=True)
        ArchiveEngine._write_archive(final_target, archive_files, scenario.password if not manual else None, progress_callback)

        # Автоудаление старых версий
        version_limit = scenario.version_limit
        if not manual and scenario.versioning and not getattr(scenario, 'overwrite', False) \
           and version_limit is not None:
            try:
                limit = int(version_limit)
                if limit > 0:
                    ArchiveEngine._cleanup_old_versions(target_folder, base_name, limit)
            except (ValueError, TypeError):
                pass

        return final_target

    @staticmethod
    def _write_archive(target_path, archive_files, password=None, progress_callback=None):
        """Создание архива из словаря {arc_path: disk_path} с поддержкой прогресса."""
        total = len(archive_files)
        processed = 0
        if password:
            with pyzipper.AESZipFile(target_path, 'w',
                                     compression=pyzipper.ZIP_DEFLATED,
                                     encryption=pyzipper.WZ_AES) as zf:
                zf.setpassword(password.encode('utf-8'))
                for arc_path, disk_path in archive_files.items():
                    zf.write(disk_path, arc_path)
                    processed += 1
                    if progress_callback:
                        progress_callback(processed / total)
        else:
            with pyzipper.ZipFile(target_path, 'w', pyzipper.ZIP_DEFLATED) as zf:
                for arc_path, disk_path in archive_files.items():
                    zf.write(disk_path, arc_path)
                    processed += 1
                    if progress_callback:
                        progress_callback(processed / total)

    @staticmethod
    def _cleanup_old_versions(directory, base_name, keep_count):
        #Удаляет старые архивы, оставляя keep_count последних + по одному за каждый месяц
        try:
            keep_count = int(keep_count)
        except (ValueError, TypeError):
            return
        if keep_count <= 0:
            return
        try:
            files = os.listdir(directory)
            archives = []
            for f in files:
                if f.startswith(base_name) and f.endswith('.zip'):
                    full = os.path.join(directory, f)
                    archives.append((full, os.path.getmtime(full), f))
            if len(archives) <= keep_count:
                return
            archives.sort(key=lambda x: x[1], reverse=True)

            to_keep = set()
            for i in range(min(keep_count, len(archives))):
                to_keep.add(archives[i][2])

            months = {}
            for full, mtime, fname in archives:
                dt = datetime.datetime.fromtimestamp(mtime)
                month_key = dt.strftime("%Y-%m")
                if month_key not in months:
                    months[month_key] = fname
            for fname in months.values():
                to_keep.add(fname)

            for full, mtime, fname in archives:
                if fname not in to_keep:
                    try:
                        os.remove(full)
                    except OSError:
                        pass
        except (FileNotFoundError, PermissionError):
            pass

    @staticmethod
    def manual_archive(source_path, target_path, password=None, progress_callback=None):
        if not os.path.exists(source_path):
            raise FileNotFoundError(f"Исходная папка не найдена: {source_path}")
        os.makedirs(target_path, exist_ok=True)
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        archive_name = f"manual_backup_{timestamp}.zip"
        target_file = os.path.join(target_path, archive_name)

        all_files = []
        for root, dirs, files in os.walk(source_path):
            for f in files:
                full_path = os.path.join(root, f)
                relative_path = os.path.relpath(full_path, source_path)
                all_files.append((full_path, relative_path))
        total = len(all_files)
        processed = 0

        if password:
            with pyzipper.AESZipFile(target_file, 'w',
                                     compression=pyzipper.ZIP_DEFLATED,
                                     encryption=pyzipper.WZ_AES) as zf:
                zf.setpassword(password.encode('utf-8'))
                for full_path, rel_path in all_files:
                    zf.write(full_path, rel_path)
                    processed += 1
                    if progress_callback:
                        progress_callback(processed / total)
        else:
            with pyzipper.ZipFile(target_file, 'w', pyzipper.ZIP_DEFLATED) as zf:
                for full_path, rel_path in all_files:
                    zf.write(full_path, rel_path)
                    processed += 1
                    if progress_callback:
                        progress_callback(processed / total)
        return target_file

    @staticmethod
    def extract_archive(archive_path, destination_path, password=None):
        if not os.path.isfile(archive_path):
            raise FileNotFoundError(f"Архив не найден: {archive_path}")
        os.makedirs(destination_path, exist_ok=True)
        with pyzipper.ZipFile(archive_path, 'r') as zf:
            if password:
                zf.setpassword(password.encode('utf-8'))
            zf.extractall(destination_path)

    @staticmethod
    def list_archive(archive_path, password=None):
        if not os.path.isfile(archive_path):
            raise FileNotFoundError(f"Архив не найден: {archive_path}")
        with pyzipper.ZipFile(archive_path, 'r') as zf:
            if password:
                zf.setpassword(password.encode('utf-8'))
            return zf.namelist()