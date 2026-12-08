export function resolveFollowup(q:string,history:{role:string;text:string}[]){
 if(!/^(and |what about |how about |tell me more|explain more)/i.test(q.trim()))return q;
 const previous=[...history].reverse().find(x=>x.role==='You'&&x.text.trim());
 return previous?previous.text.slice(0,350)+'\nFollow-up: '+q:q;
}
