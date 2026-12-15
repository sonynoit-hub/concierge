const { chromium } = require('playwright')
const assert = require('node:assert/strict')
const fs = require('node:fs')
const {pathToFileURL} = require('node:url')
const config = require('../config.json')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try {
  const p=await b.newPage()
  p.setDefaultTimeout(3000)
  const errors=[]
  p.on('pageerror',e=>errors.push(String(e)))
  for(const lang in config.languages){
   for(const path of ['','pricing/','privacy/','terms/']){
    const file='site/'+(lang==='en'?'':lang.toLowerCase()+'/')+path+'index.html'
    await p.goto(pathToFileURL(file).href)
    for(const href of await p.locator('a').evaluateAll(links=>links.map(a=>a.href).filter(h=>h.startsWith('file:')))){
     const url=new URL(href)
     assert(fs.existsSync(url),href)
     if(url.hash)assert(fs.readFileSync(url,'utf8').includes('id="'+url.hash.slice(1)+'"'),href)
    }
    assert.equal(await p.locator('h1').count(),1)
    assert.equal(await p.locator('[hreflang]').count(),7)
    assert(!/\{\w+\}/.test(await p.locator('body').textContent()),file)
    for(const width of [1440,1024,876,768,390,320]){
     await p.setViewportSize({width,height:900})
     if(await p.evaluate(()=>document.documentElement.scrollWidth>innerWidth))errors.push(file+' '+width)
     if(process.env.SNAP && lang==='en' && [390,1440].includes(width)){
      await p.waitForTimeout(120)
      await p.screenshot({path:'tmp/'+(path.slice(0,-1)||'home')+width+'.png',fullPage:true})
     }
    }
    if(path==='pricing/'){
     assert(await p.locator('table').isHidden())
     await p.locator('.mobile-plans summary').first().click()
     assert(await p.locator('.mobile-plans ul').first().isVisible())
    }
    if(!path||path==='pricing/'){
     await p.locator('.faq summary').last().click()
     await p.locator('[data-plan=month]:visible').first().click()
     assert.equal(await p.inputValue('[name=package]'),'month')
     assert.equal(await p.inputValue('[name=message]'),'')
     await p.fill('[name=message]','Test inquiry')
     await p.locator('.custom').click()
     assert.equal(await p.inputValue('[name=package]'),'custom')
     assert.equal(await p.inputValue('[name=message]'),'Test inquiry')
     assert.equal(await p.getAttribute('form','method'),'post')
    }
   }
   console.log(lang,'checked')
  }
  assert.deepEqual(errors,[])
 }finally{await b.close()}
})()
