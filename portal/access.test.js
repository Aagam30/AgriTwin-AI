import { PGlite } from '@electric-sql/pglite'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const db=new PGlite()
await db.exec(`
create role authenticated;
create role anon;
create schema auth;
create table auth.users(id uuid primary key);
create function auth.uid() returns uuid language sql stable as
  'select current_setting(''request.jwt.claim.sub'',true)::uuid';
grant usage on schema auth to authenticated;
insert into auth.users values ('00000000-0000-0000-0000-000000000001'),('00000000-0000-0000-0000-000000000002');
`)
await db.exec(readFileSync('../supabase/migrations/202612270001_farms.sql','utf8'))
const user = n => db.exec("set request.jwt.claim.sub='00000000-0000-0000-0000-00000000000"+n+"'")
await db.exec('set role authenticated')
await user(1)
const insert="insert into farms(name,district,crop,area_ha,sowing_date) values ('A','Indore','Wheat',2,'2025-10-01')"
await db.exec(insert)
await user(2)
assert.equal((await db.query('select * from farms')).rows.length,0)
assert.equal((await db.query("update farms set name='B'")).affectedRows,0)
assert.equal((await db.query('delete from farms')).affectedRows,0)
await assert.rejects(db.query("insert into farms(owner_id,name,district,crop,area_ha,sowing_date) values ('00000000-0000-0000-0000-000000000001','B','Indore','Wheat',2,'2025-10-01')"),/row-level security/)
await assert.rejects(db.query(insert.replace(',2,',',-1,')),/check constraint/)
await db.exec(insert.replace('Wheat','Soyabean'))
assert.equal((await db.query("update farms set name='B'")).affectedRows,1)
await user(1)
assert.equal((await db.query('select name from farms')).rows[0].name,'A')
assert.equal((await db.query('delete from farms')).affectedRows,1)
await db.exec('reset role;set role anon')
await assert.rejects(db.query('select * from farms'),/permission denied/)
await db.close()
console.log('Farm ownership, validation and anonymous access checks passed')
