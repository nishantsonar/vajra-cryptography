/** Experimental VAJRA-SIV v0.5. No production use. Default core avoids secret-indexed lookups at source level. */
import java.util.Arrays;
import java.security.SecureRandom;
import java.nio.ByteBuffer;
import java.io.ByteArrayOutputStream;
import java.security.MessageDigest; // isEqual only; no hash invocation
public final class Vajra {
    static final int RATE=64, STATE=128, ROUNDS=32, MAX_MSG=1<<20, MAX_AAD=1<<16;
    private static final byte[] MAGIC={0x56,0x4a,0x52,0x05};
    private static final int[][] MUL=new int[256][256], M=new int[128][128];
    private static final int[] S=new int[256];
    private static final byte[][] C=new byte[32][128];
    static int mul(int a,int b){int r=0;for(int i=0;i<8;i++){if((b&1)!=0)r^=a;a<<=1;if((a&256)!=0)a^=0x11d;b>>>=1;}return r;}
    static int next(int x){x^=x<<13;x^=x>>>17;x^=x<<5;return x;}
    static {
        int[] inv=new int[256], p=new int[256];
        for(int i=0;i<256;i++)for(int j=0;j<256;j++){MUL[i][j]=mul(i,j);if(MUL[i][j]==1)inv[i]=j;}
        for(int i=0;i<256;i++){p[i]=i; S[i]=inv[i==6?7:i==7?6:i]^3;}
        int x=0x56414a52;for(int i=255;i>0;i--){x=next(x);int j=Integer.remainderUnsigned(x,i+1);int tmp=p[i];p[i]=p[j];p[j]=tmp;}
        for(int i=0;i<128;i++)for(int j=0;j<128;j++)M[i][j]=inv[p[i]^p[128+j]];
        x=0x434f4e53;for(int r=0;r<32;r++)for(int j=0;j<128;j+=4){x=next(x);for(int b=0;b<4;b++)C[r][j+b]=(byte)(x>>>(8*b));}
    }
    // Fixed loop count and no data-dependent branches or indices in these arithmetic routines.
    private static int mulFixed(int a,int b){int r=0;for(int i=0;i<8;i++){r^=a&-(b&1);a=((a<<1)&255)^(0x1d&-(a>>>7));b>>>=1;}return r;}
    private static int subFixed(int x){
        // Swap 6 and 7 without secret-dependent branches.
        int v=x^6; int is6=((v|-v)>>>31)^1;
        v=x^7; int is7=((v|-v)>>>31)^1;
        x^=is6|is7;
        // Fixed exponent 254, valid also at x=0.
        int a=x,r=1;for(int i=0;i<8;i++){if(((254>>>i)&1)!=0)r=mulFixed(r,a);a=mulFixed(a,a);}return r^3;
    }
    static byte[] permute(byte[] input){
        if(input.length!=128)throw new IllegalArgumentException("state length");
        byte[] a=input.clone(), b=new byte[STATE];int[] s=new int[STATE];
        for(int r=0;r<ROUNDS;r++){
            for(int j=0;j<STATE;j++)s[j]=subFixed((a[j]^C[r][j])&255);
            for(int i=0;i<STATE;i++){int v=0;for(int j=0;j<STATE;j++)v^=mulFixed(s[j],M[i][j]);b[i]=(byte)v;}
            byte[] tmp=a;a=b;b=tmp;
        }
        Arrays.fill(b,(byte)0);Arrays.fill(s,0);return a;
    }
    static byte[] prefix(byte[] key,int off){byte[] s=new byte[128];System.arraycopy(key,off,s,0,32);try{return permute(s);}finally{Arrays.fill(s,(byte)0);}}
    static byte[] u64(long x){return ByteBuffer.allocate(8).putLong(x).array();}
    static byte[] concat(byte[]... a){ByteArrayOutputStream out=new ByteArrayOutputStream();for(byte[] b:a)out.writeBytes(b);return out.toByteArray();}
    static byte[] prf(byte[] prefix,byte[] data,int length){byte[] s=prefix.clone();int padded=((data.length/64)+1)*64;
        for(int off=0;off<padded;off+=64){for(int i=0;i<64;i++){int p=off+i;int v=p<data.length?data[p]&255:p==data.length?128:0;s[i]^=(byte)v;}byte[] old=s;s=permute(s);Arrays.fill(old,(byte)0);}byte[] result=Arrays.copyOf(s,length);Arrays.fill(s,(byte)0);return result;}
    static byte[] tag(byte[] p,byte[] ep,byte[] n,byte[] aad,byte[] msg){byte[] binding=prf(ep,concat(new byte[]{3},MAGIC,n),64);byte[] frame=concat(new byte[]{1},MAGIC,n,binding,u64(aad.length),aad,u64(msg.length),msg);try{return prf(p,frame,32);}finally{Arrays.fill(frame,(byte)0);Arrays.fill(binding,(byte)0);}}
    static byte[] stream(byte[] p,byte[] t,byte[] data){byte[] out=new byte[data.length];for(int off=0;off<data.length;off+=64){byte[] z=prf(p,concat(new byte[]{2},MAGIC,t,u64(off/64)),64);for(int j=0;j<Math.min(64,data.length-off);j++)out[off+j]=(byte)(data[off+j]^z[j]);Arrays.fill(z,(byte)0);}return out;}
    static void validate(byte[] key,byte[] aad){if(key==null||key.length!=64||aad==null||aad.length>MAX_AAD)throw new IllegalArgumentException("key or AAD length");}
    public static byte[] generateKey(){byte[] k=new byte[64];new SecureRandom().nextBytes(k);return k;}
    public static byte[] encrypt(byte[] key,byte[] plaintext,byte[] aad){byte[] nonce=new byte[32];new SecureRandom().nextBytes(nonce);return encrypt(key,plaintext,aad,nonce);}
    public static byte[] encrypt(byte[] key,byte[] plaintext,byte[] aad,byte[] nonce){validate(key,aad);if(plaintext==null||plaintext.length>MAX_MSG||nonce==null||nonce.length!=32)throw new IllegalArgumentException("message or nonce length");
        byte[] km=prefix(key,0), ke=prefix(key,32);try{byte[] t=tag(km,ke,nonce,aad,plaintext);return concat(MAGIC,nonce,t,stream(ke,t,plaintext));}finally{Arrays.fill(km,(byte)0);Arrays.fill(ke,(byte)0);}}
    public static byte[] decrypt(byte[] key,byte[] envelope,byte[] aad){validate(key,aad);if(envelope==null||envelope.length<68||envelope.length>MAX_MSG+68||!Arrays.equals(MAGIC,Arrays.copyOf(envelope,4)))throw new SecurityException("invalid envelope");
        byte[] km=prefix(key,0),ke=prefix(key,32),n=Arrays.copyOfRange(envelope,4,36),t=Arrays.copyOfRange(envelope,36,68);byte[] msg=null;boolean ok=false;
        try{msg=stream(ke,t,Arrays.copyOfRange(envelope,68,envelope.length));byte[] expected=tag(km,ke,n,aad,msg);ok=MessageDigest.isEqual(t,expected);Arrays.fill(expected,(byte)0);if(!ok)throw new SecurityException("invalid envelope");return msg;}finally{Arrays.fill(km,(byte)0);Arrays.fill(ke,(byte)0);if(!ok&&msg!=null)Arrays.fill(msg,(byte)0);}}
    static void verifyArithmetic(){for(int i=0;i<256;i++){if(subFixed(i)!=S[i])throw new AssertionError("S-box mismatch");for(int j=0;j<256;j++)if(mulFixed(i,j)!=MUL[i][j])throw new AssertionError("GF mismatch");}}
    private Vajra(){}
}