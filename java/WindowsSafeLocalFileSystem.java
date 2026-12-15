package lyon2.spark;

import java.io.File;
import java.io.FileNotFoundException;
import java.io.IOException;
import org.apache.hadoop.fs.FileAlreadyExistsException;
import org.apache.hadoop.fs.FileStatus;
import org.apache.hadoop.fs.LocalFileSystem;
import org.apache.hadoop.fs.Path;
import org.apache.hadoop.fs.RawLocalFileSystem;
import org.apache.hadoop.fs.permission.FsPermission;

/**
 * Pure-Java Hadoop LocalFileSystem shim for Windows.
 *
 * <p>Avoids native {@code winutils.exe} and {@code hadoop.dll} calls in
 * {@code setPermission}, {@code mkdirs}, and {@code listStatus} so students can
 * read and write Plain Parquet and MLlib models locally on Windows with only a
 * standard JDK installed.
 */
public class WindowsSafeLocalFileSystem extends LocalFileSystem {

    public WindowsSafeLocalFileSystem() {
        super(new WindowsSafeRawLocalFileSystem());
    }

    private static final class WindowsSafeRawLocalFileSystem extends RawLocalFileSystem {

        @Override
        public void setPermission(Path p, FsPermission permission) throws IOException {
            // No-op on Windows to avoid invoking winutils.exe chmod.
        }

        @Override
        public boolean mkdirs(Path f) throws IOException {
            return mkdirs(f, null);
        }

        @Override
        public boolean mkdirs(Path f, FsPermission permission) throws IOException {
            File localf = pathToFile(f);
            if (localf.exists()) {
                if (localf.isDirectory()) {
                    return true;
                }
                throw new FileAlreadyExistsException("Path exists and is not a directory: " + f);
            }
            return localf.mkdirs() || localf.isDirectory();
        }

        @Override
        public FileStatus[] listStatus(Path f) throws IOException {
            File localf = pathToFile(f);
            if (!localf.exists()) {
                throw new FileNotFoundException("File " + f + " does not exist");
            }
            if (localf.isFile()) {
                return new FileStatus[] { getFileStatus(f) };
            }
            File[] children = localf.listFiles();
            if (children == null) {
                throw new IOException("Failed to list directory: " + f);
            }
            Path qualified = this.makeQualified(f);
            FileStatus[] results = new FileStatus[children.length];
            for (int i = 0; i < children.length; i++) {
                results[i] = getFileStatus(new Path(qualified, children[i].getName()));
            }
            return results;
        }
    }
}
