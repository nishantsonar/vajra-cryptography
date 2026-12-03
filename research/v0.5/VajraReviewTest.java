import java.nio.file.*;import java.util.*;
public class VajraReviewTest {
 public static void main(String[] args)throws Exception {
  var h=HexFormat.of();int count=0;
  Vajra.verifyArithmetic();System.out.println("256 S-box and 65536 GF equivalence checks passed");
  for(String line:Files.readAllLines(Path.of("vectors.tsv"))){String[] v=line.split("\t",-1);byte[] k=h.parseHex(v[0]),n=h.parseHex(v[1]),a=h.parseHex(v[2]),m=h.parseHex(v[3]),c=h.parseHex(v[4]);if(!Arrays.equals(c,Vajra.encrypt(k,m,a,n))||!Arrays.equals(m,Vajra.decrypt(k,c,a)))throw new AssertionError("KAT");count++;if(m.length==0&&count==1){for(int i=0;i<64;i++){byte[] q=k.clone();q[i]^=1;try{Vajra.decrypt(q,c,a);throw new AssertionError("wrong key accepted");}catch(SecurityException expected){}}System.out.println("64 empty-message wrong-key mutations rejected");}}
  System.out.println(count+" cross-language vectors passed");
 }
}
