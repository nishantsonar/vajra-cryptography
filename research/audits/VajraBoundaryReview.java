import java.nio.file.*;
import java.util.*;
/** Research-only cross-language boundary-vector test. */
public class VajraBoundaryReview {
    public static void main(String[] args) throws Exception {
        var h = HexFormat.of(); int count=0, rejects=0;
        for (String line : Files.readAllLines(Path.of("boundary-vectors.tsv"))) {
            String[] v=line.split("\t",-1);
            byte[] k=h.parseHex(v[0]), n=h.parseHex(v[1]), a=h.parseHex(v[2]), m=h.parseHex(v[3]), c=h.parseHex(v[4]);
            if (!Arrays.equals(c,Vajra.encrypt(k,m,a,n)) || !Arrays.equals(m,Vajra.decrypt(k,c,a))) throw new AssertionError("vector "+count);
            try { Vajra.decrypt(k,c,Arrays.copyOf(a,a.length+1)); throw new AssertionError("wrong AAD accepted"); } catch(SecurityException expected){rejects++;}
            count++;
        }
        System.out.println("Java boundary vectors matched: "+count+"; wrong-AAD rejections: "+rejects);
    }
}
