// Shared village stock and transactional production. Independent from actor,
// renderer, pathfinding, and physical prop position. All values are units.
(function(root){
'use strict';
function create(config){
 const capacity=config.storage.capacity, labels=config.storage.resources;
 if(!Number.isSafeInteger(capacity)||capacity<=0)throw Error('Invalid storage capacity');
 const stock=new Map(Object.keys(labels).map(id=>[id,0])), produced=new Map(stock), supply=new Map(), jobs=new Map(), reservations=new Map();
 let used=0, promised=0, completed=0;
 for(const station of config.stations){
  const p=station.production;if(!p)continue;
  if(jobs.has(station.id)||!stock.has(p.output)||!Number.isSafeInteger(p.quantity)||p.quantity<=0||!Number.isSafeInteger(p.supply)||p.supply<0)throw Error('Invalid production recipe '+station.id);
  jobs.set(station.id,p);supply.set(station.id,p.supply);
 }
 function status(id){
  const p=jobs.get(id);if(!p)return 'unknown';if(reservations.has(id))return 'reserved';
  if(supply.get(id)<=0)return 'empty';if(used+promised+p.quantity>capacity)return 'full';return 'ready';
 }
 function reserve(id,owner){
  if(status(id)!=='ready'||owner===null||owner===undefined)return false;
  const p=jobs.get(id);reservations.set(id,owner);promised+=p.quantity;return true;
 }
 function cancel(id,owner){
  if(!reservations.has(id)||reservations.get(id)!==owner)return false;
  promised-=jobs.get(id).quantity;reservations.delete(id);return true;
 }
 function commit(id,owner){
  if(!reservations.has(id)||reservations.get(id)!==owner)return false;
  const p=jobs.get(id);cancel(id,owner);
  supply.set(id,supply.get(id)-1);stock.set(p.output,stock.get(p.output)+p.quantity);produced.set(p.output,produced.get(p.output)+p.quantity);used+=p.quantity;completed++;return true;
 }
 function withdraw(resource,quantity){
  if(!stock.has(resource)||!Number.isSafeInteger(quantity)||quantity<=0||stock.get(resource)<quantity)return false;
  stock.set(resource,stock.get(resource)-quantity);used-=quantity;return true;
 }
 function snapshot(){return {capacity,used,promised,completed,stock:Object.fromEntries(stock),produced:Object.fromEntries(produced),supply:Object.fromEntries(supply),jobs:Object.fromEntries([...jobs.keys()].map(id=>[id,status(id)]))};}
 return {status,reserve,cancel,commit,withdraw,snapshot,remaining:id=>supply.get(id),owner:id=>reservations.get(id)};
}
const api={create};if(typeof module!=='undefined'&&module.exports)module.exports=api;else root.NpcEconomy=api;
})(typeof globalThis!=='undefined'?globalThis:this);
