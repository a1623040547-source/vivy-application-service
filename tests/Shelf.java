package app.vivy.android;

import java.nio.file.*;
import java.util.*;
import org.json.*;
import static java.nio.charset.StandardCharsets.UTF_8;

public final class Shelf {
  static final String ID="application_service";
  static SkillImport data(JSONObject input)throws Exception {
    Map<String,String> files=new TreeMap<>();
    for(String path:input.keySet()) files.put(path,input.getString(path));
    SkillImport item=new SkillImport(new JSONObject(),"fixture",SkillImport.sha(files.toString().getBytes(UTF_8)),files);
    if(!item.dataOnly || item.hostChanges)throw new AssertionError();
    return item;
  }
  static SkillImport consumer(String version)throws Exception {
    JSONObject spec=new JSONObject().put("schema",2).put("runtime","runtime").put("hostApi",1)
      .put("id","test_reader").put("version","1.0.0").put("name","Reader")
      .put("description","Test required dependency")
      .put("dependencies",new JSONObject().put(ID,new JSONObject().put("version",version)));
    return data(new JSONObject().put(RuntimePackages.path("test_reader"),spec.toString()));
  }
  interface Attempt { void run() throws Exception; }
  static void reject(String code,Attempt attempt)throws Exception {
    try { attempt.run(); throw new AssertionError(code); }
    catch(SkillImport.Conflict conflict){if(!conflict.getMessage().equals(code))throw conflict;}
  }
  static void save(String name,RuntimePackages shelf)throws Exception {
    Files.writeString(Path.of(name+".json"),new RuntimePackages(shelf.records.toString()).active.toString());
  }
  public static void main(String[] args)throws Exception {
    JSONObject inputs=new JSONObject(Files.readString(Path.of("input.json")));
    SkillImport v1=data(inputs.getJSONObject("first")), v2=data(inputs.getJSONObject("second"));
    RuntimePackages empty=new RuntimePackages("{}"), first=empty.install(v1);
    reject("missing_dependency",()->empty.install(consumer(v1.version)));
    reject("dependency",()->first.install(consumer(v2.version)));
    RuntimePackages pinned=first.install(consumer(v1.version));
    reject("referenced",()->pinned.change(ID,v1.digest,false));
    reject("referenced",()->pinned.install(v2));
    RuntimePackages muted=first.change(ID,v1.digest,false);
    RuntimePackages restart=new RuntimePackages(muted.install(v2).records.toString());
    if(restart.records.getJSONObject(ID).getBoolean("enabled") || restart.active.length()!=0)
      throw new AssertionError("Update reactivated a disabled service");
    reject("stale",()->restart.change(ID,v1.digest,true));
    RuntimePackages restored=restart.change(ID,v2.digest,true);
    if(restored.active.length()==0)throw new AssertionError("Explicit enable failed");
    RuntimePackages removed=restored.change(ID,v2.digest,null);
    reject("stale",()->removed.change(ID,v2.digest,true));
    RuntimePackages updated=first.install(v2);
    reject("stale",()->updated.change(ID,v1.digest,false));
    RuntimePackages off=updated.change(ID,v2.digest,false);
    reject("disabled_dependency",()->off.install(consumer(v2.version)));
    save("first",first);
    save("second",updated);
    save("disabled",off);
    save("removed",off.change(ID,v2.digest,null));
    save("reenabled",off.change(ID,v2.digest,true));
    save("incompatible",first.install(data(inputs.getJSONObject("breaking"))));
  }
}
