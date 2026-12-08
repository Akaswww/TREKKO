package com.trekko.prototype;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.text.Normalizer;
import java.util.*;
public final class WordPieceTokenizer {
 private final Map<String,Integer> vocab=new HashMap<>();
 public WordPieceTokenizer(InputStream in) throws IOException {try(BufferedReader r=new BufferedReader(new InputStreamReader(in,StandardCharsets.UTF_8))){String s;int i=0;while((s=r.readLine())!=null)vocab.put(s,i++);}}
 private static boolean punct(int c){int t=Character.getType(c);return (c>=33&&c<=47)||(c>=58&&c<=64)||(c>=91&&c<=96)||(c>=123&&c<=126)||t==20||t==21||t==22||t==23||t==24||t==29||t==30;}
 private static boolean chinese(int c){return (c>=0x4e00&&c<=0x9fff)||(c>=0x3400&&c<=0x4dbf)||(c>=0x20000&&c<=0x2ceaf)||(c>=0xf900&&c<=0xfaff)||(c>=0x2f800&&c<=0x2fa1f);}
 public long[] encode(String text){StringBuilder b=new StringBuilder();text.codePoints().forEach(c->{int t=Character.getType(c);if(Character.isWhitespace(c)||Character.isSpaceChar(c))b.append(' ');else if(c!=0&&c!=0xfffd&&t!=Character.CONTROL&&t!=Character.FORMAT){if(chinese(c))b.append(' ').appendCodePoint(c).append(' ');else b.appendCodePoint(c);}});String s=Normalizer.normalize(b.toString().toLowerCase(Locale.ROOT),Normalizer.Form.NFD).replaceAll("\\p{Mn}","");b.setLength(0);s.codePoints().forEach(c->{if(punct(c))b.append(' ').appendCodePoint(c).append(' ');else b.appendCodePoint(c);});List<Integer> ids=new ArrayList<>();ids.add(101);for(String word:b.toString().trim().split("\\s+")){if(word.isEmpty())continue;List<Integer> pieces=new ArrayList<>();int start=0;boolean bad=word.codePointCount(0,word.length())>100;while(!bad&&start<word.length()){int end=word.length();Integer id=null;while(end>start){id=vocab.get((start==0?"":"##")+word.substring(start,end));if(id!=null)break;end=word.offsetByCodePoints(end,-1);}if(id==null){bad=true;break;}pieces.add(id);start=end;}if(bad)ids.add(100);else ids.addAll(pieces);if(ids.size()>=255)break;}if(ids.size()>255)ids=new ArrayList<>(ids.subList(0,255));ids.add(102);long[] out=new long[ids.size()];for(int i=0;i<out.length;i++)out[i]=ids.get(i);return out;}
}
