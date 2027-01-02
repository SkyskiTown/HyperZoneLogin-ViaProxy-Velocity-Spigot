// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.Arrays;

/** Exactly 32 binary bytes, separate from forwarding and admission keys. */
public final class VersionMetadataKey implements AutoCloseable {
    private final byte[] key;
    private boolean closed;
    private VersionMetadataKey(byte[] key) {this.key=key;}
    public static VersionMetadataKey load(Path path) throws IOException {
        if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS))throw new IOException("Missing version metadata key");
        byte[] b;
        try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){b=in.readNBytes(33);}
        try {ClientVersionMetadata.requireKey(b);return new VersionMetadataKey(b.clone());}
        catch(IllegalArgumentException e){throw new IOException("Invalid version metadata key");}
        finally{Arrays.fill(b,(byte)0);}
    }
    public synchronized byte[] copy() {if(closed)throw new IllegalStateException("Version metadata key closed");return key.clone();}
    @Override public synchronized void close(){closed=true;Arrays.fill(key,(byte)0);}
}
