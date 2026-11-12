#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
# Copyright (c) 2026 John Knipper
"""Execute the actual loader selector against a real mapped vendor PE on HOST.

Only NT/environment and loader-record interfaces are stubbed. This does not
qualify Wine loading, copy-on-write or application behavior on AROS.
"""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--qt', action='store_true', help='test the Qt timer selector instead of CEF')
for name in ('wine-source', 'vendor', 'out'):
    parser.add_argument('--'+name, type=Path, required=True)
args = parser.parse_args()
vendor = args.vendor.resolve(strict=True)
expected_sha = ('bb171aea9b12eab1ceab72b51f1002fe5d1dbba0ea8c56579371f8bc2114a01f' if args.qt else
                '40a9dbe47f3a2b76d1065db8ac11a0f92bc0d5c0f938050ec252f8f28eeec91f')
assert hashlib.sha256(vendor.read_bytes()).hexdigest() == expected_sha
source = (args.wine_source/'dlls/ntdll/loader.c').read_text()
signature = 'static NTSTATUS aros_qt_timer_yield(' if args.qt else 'static void aros_cef_mem_reset('
function = signature+source.split(signature, 1)[1].split('\n}\n', 1)[0]+'\n}\n'
function = function.replace('#ifdef __i386__', '#if 1')
out = args.out.resolve()
out.mkdir(parents=True, exist_ok=False)
harness = r'''
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <unistd.h>
typedef uint8_t BYTE;
typedef uint16_t WCHAR;
typedef uint32_t DWORD;
typedef uint32_t ULONG;
typedef int32_t LONG;
typedef uint32_t NTSTATUS;
typedef size_t SIZE_T;
#define STATUS_SUCCESS 0
#define PAGE_EXECUTE_READWRITE 0x40
typedef int BOOL;
typedef void *HMODULE;
#define TRUE 1
#define FALSE 0
#define ARRAY_SIZE(x) (sizeof(x)/sizeof((x)[0]))
#define IMAGE_FILE_MACHINE_I386 0x14c
#define IMAGE_NT_OPTIONAL_HDR32_MAGIC 0x10b
#define IMAGE_SCN_MEM_WRITE 0x80000000u
#define IMAGE_SCN_MEM_EXECUTE 0x20000000u
typedef struct {uint16_t Length,MaximumLength; WCHAR *Buffer;} UNICODE_STRING;
typedef struct {uint16_t Machine,NumberOfSections; DWORD TimeDateStamp,syms,nsyms; uint16_t SizeOfOptionalHeader,flags;} FILE_HEADER;
typedef struct {uint16_t Magic; BYTE pad[54]; DWORD SizeOfImage;} OPTIONAL_HEADER;
typedef struct {DWORD Signature; FILE_HEADER FileHeader; OPTIONAL_HEADER OptionalHeader;} IMAGE_NT_HEADERS;
typedef struct {BYTE Name[8]; union {DWORD VirtualSize;} Misc; DWORD VirtualAddress,raw_size,raw,reloc,line; uint16_t nr,nl; DWORD Characteristics;} IMAGE_SECTION_HEADER;
#define IMAGE_FIRST_SECTION(n) ((IMAGE_SECTION_HEADER *)((BYTE *)&(n)->OptionalHeader+(n)->FileHeader.SizeOfOptionalHeader))
typedef struct {struct {void *DllBase; UNICODE_STRING BaseDllName; DWORD SizeOfImage;} ldr;} WINE_MODREF;
static int opt_in=1,messages;
#define MESSAGE(...) (++messages)
static unsigned length(const WCHAR *s) {unsigned n=0;while(s[n])++n;return n;}
static int wcsnicmp(const WCHAR *a,const WCHAR *b,unsigned n) {
    while(n--) {unsigned x=*a++,y=*b++;if(x>='A'&&x<='Z')x+=32;if(y>='A'&&y<='Z')y+=32;if(x!=y)return 1;}return 0;
}
static void RtlInitUnicodeString(UNICODE_STRING *s,const WCHAR *v) {s->Buffer=(WCHAR *)v;s->Length=length(v)*2;s->MaximumLength=s->Length+2;}
static int RtlQueryEnvironmentVariable_U(void *env,UNICODE_STRING *name,UNICODE_STRING *v) {
    if(!opt_in)return 1;v->Buffer[0]='1';v->Length=2;return 0;
}
static IMAGE_NT_HEADERS *RtlImageNtHeader(HMODULE base) {DWORD offset;memcpy(&offset,(BYTE *)base+60,4);return (IMAGE_NT_HEADERS *)((BYTE *)base+offset);}
static unsigned protect_calls,flush_calls,fail_call,fail_flush;
#define NtCurrentProcess() ((void *)-1)
static void host_protect(void *base,size_t size,int prot) {
    size_t granule=(size_t)sysconf(_SC_PAGESIZE);uintptr_t start=(uintptr_t)base&~(granule-1);
    uintptr_t end=((uintptr_t)base+size+granule-1)&~(granule-1);assert(!mprotect((void *)start,end-start,prot));
}
static NTSTATUS NtProtectVirtualMemory(void *process,void **base,SIZE_T *size,ULONG prot,ULONG *old) {
    ++protect_calls;assert(*size==4096);if(protect_calls==fail_call)return 0xc0000022;
    /* HOST executes the selector, never the vendor instructions. Model the
     * write permission with real mprotect; executable/cache semantics remain
     * an AROS/Wine runtime gate. */
    *old=0x20;host_protect(*base,*size,prot==PAGE_EXECUTE_READWRITE?PROT_READ|PROT_WRITE:PROT_READ);return 0;
}
static NTSTATUS NtFlushInstructionCache(void *process,void *base,SIZE_T size) {++flush_calls;assert(size==4096);return fail_flush?0xc0000022:0;}
'''
tests = r'''
int main(int argc,char **argv) {
    assert(argc==2); FILE *f=fopen(argv[1],"rb");assert(f);fseek(f,0,SEEK_END);long len=ftell(f);rewind(f);
    BYTE *file=malloc(len);assert(file&&fread(file,1,len,f)==(size_t)len);fclose(f);
    IMAGE_NT_HEADERS *nt=RtlImageNtHeader(file);size_t size=nt->OptionalHeader.SizeOfImage;
    BYTE *a=mmap(NULL,size,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);
    BYTE *b=mmap(NULL,size,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);assert(a!=MAP_FAILED&&b!=MAP_FAILED&&a!=b);
    memcpy(a,file,4096);IMAGE_SECTION_HEADER *s=IMAGE_FIRST_SECTION(nt);
    for(unsigned i=0;i<nt->FileHeader.NumberOfSections;i++)if(s[i].raw_size) {
        assert((size_t)s[i].raw+s[i].raw_size<=(size_t)len);assert((size_t)s[i].VirtualAddress+s[i].raw_size<=size);
        memcpy(a+s[i].VirtualAddress,file+s[i].raw,s[i].raw_size);
    }
    free(file);
    const unsigned offs[]={1,7,12,19},rvas[]={0x8e6578a,0x97bc664,0x8fb56e2,0x97bc680};
    for(unsigned run=0;run<2;run++) {
        BYTE *base=run?b:a;if(run)memcpy(b,a,size);
        for(unsigned i=0;i<4;i++){DWORD value=(DWORD)(uintptr_t)base+rvas[i];memcpy(base+0x19e5890+offs[i],&value,4);}
        DWORD *discard=(DWORD *)(base+0x9814618);*discard=~0u;
        WINE_MODREF wm={0};wm.ldr.DllBase=base;wm.ldr.SizeOfImage=size;RtlInitUnicodeString(&wm.ldr.BaseDllName,L"libcef.dll");
        opt_in=0;aros_cef_mem_reset(&wm);assert(*discard==~0u);opt_in=1;
        RtlInitUnicodeString(&wm.ldr.BaseDllName,L"other.dll");aros_cef_mem_reset(&wm);assert(*discard==~0u);RtlInitUnicodeString(&wm.ldr.BaseDllName,L"libcef.dll");
        IMAGE_NT_HEADERS *header=RtlImageNtHeader(base);header->FileHeader.TimeDateStamp++;aros_cef_mem_reset(&wm);assert(*discard==~0u);header->FileHeader.TimeDateStamp--;
        base[0x19e5890]^=1;aros_cef_mem_reset(&wm);assert(*discard==~0u);base[0x19e5890]^=1;
        base[0x8fb56e2]^=1;aros_cef_mem_reset(&wm);assert(*discard==~0u);base[0x8fb56e2]^=1;
        s=IMAGE_FIRST_SECTION(header);unsigned data=0;for(unsigned i=0;i<header->FileHeader.NumberOfSections;i++)if(s[i].VirtualAddress<=0x9814618&&0x9814618-s[i].VirtualAddress<s[i].Misc.VirtualSize)data=i;
        DWORD flags=s[data].Characteristics;s[data].Characteristics&=~IMAGE_SCN_MEM_WRITE;aros_cef_mem_reset(&wm);assert(*discard==~0u);s[data].Characteristics=flags;
        BYTE *before=malloc(size);assert(before);memcpy(before,base,size);int marker=messages;
        aros_cef_mem_reset(&wm);assert(*discard==0&&messages==marker+1);
        for(size_t i=0;i<size;i++)assert(base[i]==(i>=0x9814618&&i<0x981461c?0:before[i]));free(before);
        aros_cef_mem_reset(&wm);assert(*discard==0);
    }
    munmap(a,size);munmap(b,size);puts("PASS actual CEF loader selector: two relocated images, exact four-byte change, opt-in/name/version/code/literal/writability refusals");return 0;
}
'''
qt_tests = r'''
int main(int argc,char **argv) {
    assert(argc==2);FILE *f=fopen(argv[1],"rb");assert(f);fseek(f,0,SEEK_END);long len=ftell(f);rewind(f);
    BYTE *file=malloc(len);assert(file&&fread(file,1,len,f)==(size_t)len);fclose(f);
    IMAGE_NT_HEADERS *nt=RtlImageNtHeader(file);size_t size=nt->OptionalHeader.SizeOfImage;
    BYTE *base=mmap(NULL,size,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANON,-1,0);assert(base!=MAP_FAILED);
    memcpy(base,file,4096);IMAGE_SECTION_HEADER *s=IMAGE_FIRST_SECTION(nt);
    for(unsigned i=0;i<nt->FileHeader.NumberOfSections;i++)if(s[i].raw_size) {
        assert((size_t)s[i].raw+s[i].raw_size<=(size_t)len);assert((size_t)s[i].VirtualAddress+s[i].raw_size<=size);
        memcpy(base+s[i].VirtualAddress,file+s[i].raw,s[i].raw_size);
    }
    free(file);BYTE *before=malloc(size);assert(before);memcpy(before,base,size);
    WINE_MODREF wm={0};wm.ldr.DllBase=base;wm.ldr.SizeOfImage=size;RtlInitUnicodeString(&wm.ldr.BaseDllName,L"Qt5Core.dll");
    opt_in=0;assert(!aros_qt_timer_yield(&wm));assert(!protect_calls&&!memcmp(base,before,size));opt_in=1;
    RtlInitUnicodeString(&wm.ldr.BaseDllName,L"other.dll");assert(!aros_qt_timer_yield(&wm));assert(!protect_calls&&!memcmp(base,before,size));RtlInitUnicodeString(&wm.ldr.BaseDllName,L"Qt5Core.dll");
    nt=RtlImageNtHeader(base);nt->FileHeader.TimeDateStamp++;assert(!aros_qt_timer_yield(&wm));assert(!protect_calls);nt->FileHeader.TimeDateStamp--;
    for(unsigned i=0;i<3;i++){unsigned at=i==0?0x1df5f2:i==1?0x1df63a:0x1df762;base[at]^=1;assert(!aros_qt_timer_yield(&wm));assert(!protect_calls);base[at]^=1;}
    fail_call=1;assert(aros_qt_timer_yield(&wm)==0xc0000022);assert(!memcmp(base,before,size)&&protect_calls==1&&!flush_calls);
    protect_calls=0;fail_call=2;assert(aros_qt_timer_yield(&wm)==0xc0000022);assert(protect_calls==2&&flush_calls==1);
    host_protect(base+0x1df000,4096,PROT_READ|PROT_WRITE);memcpy(base,before,size);
    protect_calls=flush_calls=fail_call=0;fail_flush=1;assert(aros_qt_timer_yield(&wm)==0xc0000022);assert(protect_calls==2&&flush_calls==1);
    host_protect(base+0x1df000,4096,PROT_READ|PROT_WRITE);memcpy(base,before,size);
    protect_calls=flush_calls=fail_flush=0;host_protect(base+0x1df000,4096,PROT_READ);
    assert(!aros_qt_timer_yield(&wm));assert(protect_calls==2&&flush_calls==1);
    unsigned changed=0;for(size_t i=0;i<size;i++)if(base[i]!=before[i]) {assert((i>=0x1df5f4&&i<0x1df5f8)||(i>=0x1df63c&&i<0x1df640));changed++;}assert(changed==8);
    for(unsigned i=0;i<2;i++){unsigned at=i?0x1df63a:0x1df5f2;LONG delta;memcpy(&delta,base+at+2,4);assert(at+6+delta==0x1df762);}
    munmap(base,size);free(before);puts("PASS actual Qt selector: exact eight-byte change, branch targets, opt-in/identity/signature refusals, protection and cache failures");return 0;
}
'''
(out/'test.c').write_text(harness+function+(qt_tests if args.qt else tests))
subprocess.run(['clang','-O2','-fshort-wchar','-Wno-pointer-to-int-cast',str(out/'test.c'),'-o',str(out/'test')],check=True)
result = subprocess.run([str(out/'test'),str(vendor)],text=True,capture_output=True,check=True)
(out/'result.json').write_text(json.dumps({'verdict':'HOST_SELECTOR_PASS_NOT_AROS_RUNTIME','stdout':result.stdout,
    'loader_source_sha256':hashlib.sha256(source.encode()).hexdigest()},indent=2)+'\n')
print(result.stdout,end='')
