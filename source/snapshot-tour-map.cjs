const {chromium}=require('playwright');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1160,height:850},offline:true});
  const root=path.resolve(__dirname,'../comparison');
  await page.goto(pathToFileURL(path.join(root,'full-tour-map.svg')).href);
  await page.locator('svg').screenshot({path:path.join(root,'full-tour-map.png')});
 }finally{await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
