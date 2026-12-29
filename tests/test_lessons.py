"""Smoke-test the lesson data, rendering, progress and timed chart controls in Node."""
from pathlib import Path
import shutil
import subprocess

import pytest


def test_lessons_require_a_click_on_first_and_return_visits():
    if not shutil.which("node"):
        pytest.skip("Node is required for the browser logic checks")
    code = r"""
    const assert = require("node:assert/strict"), vm = require("node:vm"), fs = require("node:fs");
    const data = fs.readFileSync("public/series.json", "utf8");
    const script = ["model","explain","lessons","terminal"].map(n =>
        fs.readFileSync("public/"+n+".js","utf8")).join("\n");
    for(const progress of [null, "[1,0,0]", "[2,2,2]"]){
      let opened=0;
      const nodes = {data:{textContent:data}};
      const el = id=>nodes[id]??={
        clientWidth:350,clientHeight:240,classList:{add(){},remove(){}},
        setAttribute(){},addEventListener(){},focus(){},showModal(){opened++}
      };
      vm.runInNewContext(script,{
        document:{getElementById:el,querySelectorAll:()=>[],addEventListener(){}},
        window:{addEventListener(){},matchMedia:()=>({matches:false})},
        localStorage:{getItem:()=>progress},location:{protocol:"https:",hash:""}
      });
      assert.match(nodes.main.innerHTML,/U.S. Treasury yield curve/);
      assert.equal(opened,0);
      nodes.lessons.onclick();
      assert.equal(opened,1);
      assert.equal(nodes.dialogTitle.textContent,"Mini lessons");
    }
    """
    subprocess.run(["node", "-e", code], cwd=Path(__file__).resolve().parents[1], check=True)


def test_lesson_examples_and_playback():
    if not shutil.which("node"):
        pytest.skip("Node is required for the browser logic checks")
    code = """
    const assert = require("node:assert/strict"), vm = require("node:vm"), fs = require("node:fs");
    const nodes = {}, buttons = [{},{},{}], data = fs.readFileSync("public/series.json","utf8");
    const element = () => ({focus(){},scrollIntoView(){},setAttribute(){},classList:{remove(){}}});
    let saved, tick;
    const context = vm.createContext({
      assert, buttons, nodes, location:{protocol:"https:"},
      localStorage:{getItem:()=>saved,setItem:(_,value)=>saved=value},
      document:{getElementById:id=>nodes[id]??=(id==="data"?{textContent:data}:element()),
                querySelectorAll:()=>buttons},
      setInterval:fn=>{tick=fn;return 1}, clearInterval:()=>{tick=null}
    });
    const script=["model","explain","lessons","terminal"].map(n=>
      fs.readFileSync("public/"+n+".js","utf8")).join("\\n").split("window.addEventListener('hashchange'")[0];
    vm.runInContext(script,context);
    vm.runInContext(`
      const courses=curriculum();
      assert.equal(courses.length,3);
      const steps=courses.flatMap(c=>c.steps);
      assert.equal(steps.length,6);
      for(const q of steps){
        assert.equal(q.choices.length,3);
        assert.ok(q.why.length>20);
        q.hints.forEach((h,i)=>assert.equal(!!h,i!==q.answer));
        assert.doesNotMatch(comparison(q),/NaN|undefined|Infinity/);
      }
      assert.equal(steps[0].choices[steps[0].answer],'−106 bp');
      assert.equal(steps[1].values[2][1],'4.20%');
      assert.equal(steps[2].values[0][1],'−0.52');
      assert.equal(steps[3].values[1][1],'+0.84');
      assert.equal(steps[4].values[1][1],'$112.24');
      assert.equal(steps[5].values[1][1],'-2.80%');
      const before=JSON.stringify(state);
      $('modal').open=true;
      for(let i=0;i<3;i++)for(let j=0;j<2;j++){
        const q=courses[i].steps[j];
        lesson(i,j);
        buttons[(q.answer+1)%3].onclick();
        assert.match($('hint').textContent,/Try again/);
        assert.equal(progress[i],j);
        buttons[q.answer].onclick();
        assert.equal(progress[i],j+1);
      }
      assert.equal(before,JSON.stringify(state));
      view={y:[1,2,3]};pos=2;
      inspect=i=>pos=i;
      playChart();
      assert.equal(pos,0);
    `,context);
    assert.equal(saved,'[2,2,2]');
    tick();
    assert.equal(vm.runInContext('pos',context),1);
    tick();
    assert.equal(tick,null);
    vm.runInContext('playChart();moveTo(1);assert.equal(pos,1)',context);
    assert.equal(tick,null);
    """
    subprocess.run(["node", "-e", code], cwd=Path(__file__).resolve().parents[1], check=True)
