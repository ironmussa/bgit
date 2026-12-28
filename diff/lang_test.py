"""Headings of hunks and words in the languages of the attribute `diff`, on lines of our own and random changes of them, git against bgit.
python3 -I diff/lang_test.py [--quick] [LANGUAGE...]   BGIT names another program than bin/bgit."""
import os, random, re, shutil, subprocess, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); B = os.environ.get("BGIT", H + "/bin/bgit"); W = H + "/work/diff/lang"
N = 300 if "--quick" in sys.argv else 2000; ONLY = [a for a in sys.argv[1:] if a[0] != "-"]
E = {**{k: v for k, v in os.environ.items() if not k.startswith("GIT_")}, "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "LC_ALL": "C"}
# For each language lines that may be headings, and signs that words are made of.
S={
'ada':(['procedure Main is','function F (X : Integer) return Integer is','package body P is','package Q is new R','task T;','protected type L','with Ada.Text_IO;','  with','withal','procedure Old renames New;','function A is separate','PROCEDURE X','procedures x','is new','task','within x','with;y'],'X x_1 => .. ** := /= >= <= << >> <> 16#FF# 1_000 -3 2.5e+10 1E3 ( ) ; . e'),
'bash':(['foo() {','foo () (','function bar {','function bar() {','function  b-z {','  a_1(  )  {  echo; }','function bar ((','x() [[ -n $y ]]','x()','function q','functionx {','echo foo() {','1a() {','a.b() {','x( ) (( 1','function f(( 1','function f{','f(){ x'],'foo $bar ${x} "a b" | && ; $((1+2)) x=y'),
'bibtex':(['@article{key,','@book{ Knuth97 , a={b}','  @misc{x y','x @inbook{k','@article','@{x','@a k','@a{"q','@a{k#','author = {A}','@ab {  k:9%'],'= { } " a , @x abc 12 a=b {T}he'),
'cpp':(['int main(void)','public:','out: // c','out: /* c */','out : ','foo: bar','struct X {','::ns::f()',' :: f()',':: f()','  int x;','_f()','#define X','a::b() {','default:  ','x:y','namespace a','1a','::1','label:;','l:/x','::'],'a b_1 1 1.5 .5 1.5e-3f 0x1F 0b11u 1UL 0xgg += -= -> ->* .* <=> <<= >>= << >> && || :: ++ -- == != <= >= ( ) ; * . , % ^ | & 1e+5 -7 1.2.3'),
'csharp':(['public static void Main(string[] args)','  private Foo()','foo(bar)','if (x)','public int X','int x','return foo(x)','dog bark(x)','iffy bark(x)','class A','public sealed partial class B : C','namespace N.M','  internal struct S','record R(int a)','public record struct Q','void F() {','async Task<int> G(int x)  ','public async int P','List<int> A<T>(T x) where','new Foo(x)','enum E','abstract int Q','  ~Foo()','x y z','x y z()'],'a B_1 1 1.5 1e5 -3 1.5f 0x1F 0b1 5L -> :: + += -= == && || << >> <<= ++ -- => ?? ( ) . ; -1.5e-3'),
'css':(['p.header {','.cls {','#id {','@media x {',':root {','[a=b] {','color: red;','  a {','a,','b:','a: ','*{','-x {','p::after','1a','_z','A B  ','.','#','[','..a','::a','a;  '],'color -moz-box #fff #FFZ 12px -5 1.5em red; : , . a_b _x --v'),
'dts':(['/ {','/{','&uart0 {','  soc: soc@0 {','compatible = "x";','reg;','&','_x','  cpu@1','/dts-v1/','#include <x>','/ x','&1','/* c','a b'],'a,b #cells 0x10 <1 2> ( ) + - * / % >> << && || ! ~ & | ^ a.b-c ? : ; = == <= u-boot,x'),
'elixir':(['defmodule A.B do','  def f(x) do','defp g','defmacro m(x)','defmacrop m','defimpl P, for: X','defprotocol Q do','test "x" do','testing x','def','describe "x" do','defstruct a','def\tx'],':atom @attr name? name! A.B 1_000 0xFF 0o17 0b11 1.5e-10 -3 + - ++ -- <> |> == != === !== =~ -> <- => :: ~> <~ ~>> <<~ <~> <|> <<< >>> &&& ||| ^^^ ~~~ && || :"x" \\\\ // .. ... ** :+ :== :<> :-> %A{} %a{ } %{ } %Foo{} :%a{} << >> x: 0xg 1e5 +++ --- ..//'),
'fortran':(['program x','PROGRAM X','module m','module procedure p','MODULE PROCEDURES x','end program x','endprogram x','end module','block data b','blockdata b','end block data x','subroutine s(a)','end subroutine s','real function f(x)','integer*4 recursive function g','C comment function x','c x','* function x','  ! function x',"'a' function f",'function 1','x = function f','pure elemental subroutine q','module','a!b function f','call subroutine x','endsubroutine x','end function y','"q" subroutine z'],'x a_1 1.5 2E14.4 9X 1.0_8 1_dp .eq. .NE. .and. .xx. .true. // ** :: /= <= >= == < > = -3 +5.e3 1d0 F8.3 ( ) * .neqv. 3I5 a%b 1. .5'),
'fountain':(['.FORCED','..not','INT. HOUSE','int house','EXT./INT. X','INT./EXT. CAR','INT/EXT. CAR','I/E. X','i/e x','EST. Y','interior','  INT. X','. x','ie. x','intx','i/ext. x','EXT','int-x'],'a - b-c -- x. (y) INT. e'),
'golang':(['func main() {','func (r *T) X() int {','type A struct {','type B interface {','  type C struct { x int }','type D struct','type E int','type F = struct{}','functor x','func','type G  struct  {  // c','x type A struct {','typed A struct','type struct','type I interface{ X() }; type J struct {','type S map[string]struct{}','type M structure {'],'a b_1 1 1.5 -3 1e+5i 0xFF 0xFFi 5i := += &^= &^ <- ... << >> == != ++ -- && || ( ) . , ; & ^ = 0b11 .5'),
'html':(['<h1>x</h1>','<H2 class="a">','  <h6>','<h7>','<h1','<h3x>y','<hr>','x <h1>','<h1/>','<h1 >','<h2  a>','<h1 a'],'a <b> c=d <p class="x"> </p> a<b x>y == <>'),
'java':(['public class A {','class B','  interface I','enum E { A }','abstract class C extends D','record P(int x) {}','non-sealed class Q','public void f(int x) {','Foo() {','  public Foo() {','int x();','int x() { a; }','return foo(x)','ifx foo(x)','newx foo(x)','List<Map<A, B>> g(','@Override public int h()','Public class X','String[] a(','a.b c (d','x = f(y)','char... z(','int f (','<T> void m(','static <T extends A & B> T n(T x)','classy x','casex y(z','x & y(z','throwx y()','whale y('],'a B_1 1 1.5 1e5 1.5f 0x1F 5L -> :: + += >>> >>>= >> << <<= && || == != ++ -- ( ) . ; -3 0b11 1.5e-3'),
'kotlin':(['fun main() {','  private fun f(x: Int)','class A','data class B(val x: Int)','interface C','val x = fun y','override suspend fun g','Fun x','object O','fun','private  class  D','inner_x class E','annotation class F','fun interface G','sealed interface H','x.y fun z'],'a b_1 1 1_000 0xFF_FF 0b1_0UL 1.5f .5 1.5e-3 1.e5 += === !== == != && || -> .* !! ?. ?: :: .. ++ -- ( ) . , <= >= *= / . ... %== &= 1L 5.. ^= |= .5_0f 1..2 !'),
'markdown':(['# a','## b','   ### c','    # d','####### e','#f','#','#\tx','###### g','a # b',' # h ##'],'a <b> c=d ** x-y [a](b)'),
'matlab':(['classdef A < B','function y = f(x)','  function g','%% cell','%%% cell','%%%% cell','%%x','## s','### s','  %% s','functionx','%% ','##','classdef','function\tq'],"a b_1 1 1.5e-3 -3 == ~= <= >= .* ./ .\\ .^ .' || && ( ) * ' = ~ & |  1+2 a.b"),
'objc':(['- (void)foo:(int)x {','+ (id) bar','-(NSString *)s','@implementation A','@interface B : C','@protocol D','  @implementation E','@end','int main(int c)','static int f (x','foo(x)','return f(x)','iff f(x)','int f();','- foo','@implementation','if (x)','a b c(d','- (a<b>)q','- () z','- (int)1'],'a B_1 1 1.5f 0x1F 5L -> :: + += << >>= && || == ++ -- ( ) . ; @x -3 1e5 [a b] : *'),
'pascal':(['procedure P;','function F(x: T): U;','class procedure Q','class function R','class  var','constructor C;','destructor D;','interface','implementation','initialization','finalization','TFoo = class(TBar)','X = record','  procedure S','Y=class','y = packed record','a = classy','a := class','procedures','begin','unit A','x = 1; class'],'a b_1 1 1.5e-3 -3 $FF <> <= >= := .. ( ) = 0xFF 0b1 ; . + *'),
'perl':(['package Foo;','package  Bar','sub f {','sub f','sub f;','sub f { # c','sub f($$) {','sub f($$);','sub f : lvalue {','sub A::b {',"sub a'b {",'sub f { return 1 }','BEGIN {','END','BEGIN { x','AUTOLOAD {','DESTROY { # x','=head1 NAME','=head2 x','=head x','=item x','=head1','  sub x {','sub f # c','sub {','sub f($x) : a(b) {','INIT;','CHECK','UNITCHECK {','sub  f  {  ','package','sub f :a ;','sub f(a) # c;','sub f:x','=head12 x','package\tFoo'],"a b_1 a'b $x @y %h 0x1F 0b11 1_000 1.5 3..5 1.5e-3 1e+5 -e -f -z -Q => ~~ :: -> ++ -- ** =~ !~ == != <=> <= >= && || // ... .. << >> += -= .= *= /= %= x= &= |= ^= **= <<= >>= &&= ||= //= \\ ( ) ; . , < > ! 0xF.8 a:b 1._5 3. .5 &. ^^"),
'php':(['function f($x) {','public static function g()','final class A','abstract class B extends C','class D','interface E','trait F','enum G: string','private  function h','functions x','  final public function i','class','final abstract class J','readonly class K','return function x','static fn x','final interface L','abstract trait M','Class N','final  enum O'],'$a b_1 1 1.5 -3 0xFF 0b11 += -= .= == === != !== <=> -> => :: && || ++ -- << >> <<= ** ( ) ; . ? 1.5f'),
'python':(['class A:','def f(x):','  async def g():','async  def h','class  B(C)','classy x','def','define x','async x','@dec','asyncdef x'],'a b_1 1 1.5 -3 1e5j 0xFF 0xFFL 5l += -= // //= << <<= >> >>= ** **= == != <= >= -> := && ( ) . : @ @= 0o17 0b11 ->'),
'ruby':(['class A < B','module M','  def f(x)','defx','def','class << self','define_method x','def\tz','module'],"a b_1 @x @@y $z 1 1.5 -3 0xFF ?a ?\\C-a ?\\M-x ?\\C-\\M-y ?\\n // == != === <=> << >> <<= += .. ... :: =~ !~ && || => ** ( ) . : a? b! ||= -> 0b11 @1 $1 /="),
'rust':(['fn main() {','pub fn f<T>(x: T) -> U {','pub(crate) struct S {','struct U;','enum E {','impl<T> X for Y {','impl Z','trait T {','mod m {','mod n;','unsafe fn g()','pub async fn h()','extern "C" fn i() {','const fn j() {','pub const unsafe fn k() {','macro_rules! m {','union V {','structural x','let x = fn y','pub  trait W','pub(in a::b) fn q','async unsafe fn r','const X: u8','extern fn s','fn<T>','pub(crate)fn t','impl','extern "C" {','macro_rules!x','default fn u','pub(a) (b) fn c'],"a b_1 'a 1 1_000 0xFF_u8 0b11 0o17 1.5 1.5e-3 1.5f32 1.e5 1e10 1..2 5usize += == != <= >= << >> <<= && || -> => .. ..= ... :: ++ ( ) . ; ! ? & | r#x 1f32 0x1.8 1.0e+3_f64 1. 1.x 2.0E5"),
'scheme':(['(define (f x)','(define x 1)','  (define* (g)','(define-syntax m','(define/public (h)','(defstruct p)','(library (a b)','(module m racket','(struct pt (x))','(class object%','(definex y)','(def x)','(define','(modulex','(struct+ x','(defmethod/x','( define x)','(let ((x','(class* a','(defsyntax- z','(module- z','(define\tx','(defproto x','(defalias x','(defrecord x'],"a b-c |x y| (f x) [g y] {h z} |a (b| 'q #t |a\\|b| a|b c|d 1.5 \"s t\" || |"),
'tex':(['\\section{A}','\\subsection{B}','\\subsubsection*{C}','\\chapter{D}','\\part*{E}','  \\section{F}','\\section [x]{G}','\\paragraph{H}','\\sections{I}','\\subchapter{J}','\\section*','\\section','\\part {x}','\\subpart{K}'],'\\foo \\a@b \\% \\\\ {x} abc 12 a1 \u00e9t\u00e9 $x^2$ \\section{A} -- , \\1 \\'),
}
R=random.Random(int(os.environ.get('SEED','1')))
def mut(s):
    s=list(s)
    for _ in range(R.choice([1,1,2,3])):
        i=R.randrange(len(s)+1);k=R.randrange(5)
        if k==0:del s[i:i+1]
        elif k==1:s[i:i]=R.choice([' ','\t','  ',';','(',')','{','_','x',':','=','<','1','-','/','.','!','#','"',"'",'a'])
        elif k==2 and i<len(s):s[i]=s[i].swapcase()
        elif k==3:s[i:i]=[' ']
        elif i<len(s):s[i]=R.choice(' \t;x')
    return ''.join(s)
def git(d,*a,exe='git'):return subprocess.run([exe,*a],cwd=d,capture_output=True,env=E).stdout
def two(l,a,b):
    d=W+'/r';shutil.rmtree(d,ignore_errors=True);os.makedirs(d);git(d,'init','-q');open(d+'/.gitattributes','w').write('f diff='+l+'\n')
    for t in (a,b):open(d+'/f','wb').write(t);git(d,'add','-A');git(d,'-c','user.name=a','-c','user.email=a@b','commit','-qm','x')
    return d
# Rust: ours are the numbers of the Rust reference. git also takes digits and letters that are no number for one, or cuts elsewhere, where a number runs into something else.
RUST=re.compile(rb'(0b[01_]+|0o[0-7_]+|0x[0-9a-fA-F_]+|[0-9][0-9_]*)([iu](8|16|32|64|128|size))?|[0-9][0-9_]*(\.|(\.[0-9][0-9_]*)?([eE][-+]?[0-9_]+)?(f32|f64)?)')
def no_number(l,*lines):return l=='rust' and any(not RUST.fullmatch(m) for z in lines for m in re.findall(rb'(?<![A-Za-z_])[0-9](?:(?<=[eE])[-+]|[A-Za-z0-9_.])*',z))
bad=0;odd=0
for l in (ONLY or S):
    heads,soup=S[l];soup=soup.split(' ');nh=nw=0;hs=list(heads);hs+=[mut(R.choice(heads)) for _ in range(N)]
    hs=[h.replace('\n','') for h in hs]
    a=''.join(h+'\n)%d\n'%i for i,h in enumerate(hs)).encode();b=''.join(h+'\n)%dy\n'%i for i,h in enumerate(hs)).encode()
    d=two(l,a,b);x,y=[[m.split(b'@@',2)[2] for m in git(d,'diff','-U0','HEAD^','HEAD',exe=e).split(b'\n') if m.startswith(b'@@')] for e in ('git',B)]
    if len(x)!=len(hs) or len(y)!=len(x):print(l,'COUNT',len(x),len(y),len(hs))
    last=None
    for h,p,q in zip(hs,x,y):
        if p!=q and (p,q)!=last:nh+=1;print(f'{l} HEADING {h!r}: git {p!r} ours {q!r}') if nh<=8 else 0
        last=(p,q)
    ls=[]
    for _ in range(N):
        t=[]
        for _ in range(R.randrange(1,6)):t.append(R.choice(soup));t.append(R.choice(['','',' ']))
        ls.append(''.join(t))
    ws=[R.choice([mut(z),mut(z),' '.join(z)]) if R.random()<.9 else z for z in ls]
    # each line is a change of its own
    a=''.join(z+'\n'+'\n'.join('@@@%d'%i for _ in range(1))+'\n' for i,z in enumerate(ls)).encode();b=''.join(z+'\n@@@%d\n'%i for i,z in enumerate(ws)).encode()
    d=two(l,a,b);x,y=[git(d,'diff','-U0','--word-diff=porcelain','HEAD^','HEAD',exe=e).split(b'\n@@ ') for e in ('git',B)]
    for p,q in zip(x,y):
        p=p.split(b'\n',1)[-1];q=q.split(b'\n',1)[-1]
        if p!=q and no_number(l,*(b''.join(m[1:] for m in p.split(b'\n') if m[:1] in (b' ',k)) for k in (b'-',b'+'))):odd+=1
        elif p!=q:nw+=1;print(f'{l} WORDS\n  git  {p!r}\n  ours {q!r}') if nw<=6 else 0
    print(l,'headings',len(hs),'differ',nh,'words',len(x),len(y),'differ',nw,flush=True);bad+=nh+nw
print(f'{odd} lines with numbers that Rust does not have differ') if odd else 0; print(f'{bad} failed'); sys.exit(bool(bad))
