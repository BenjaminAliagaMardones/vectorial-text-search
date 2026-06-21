create extension if not exists vector;

drop table if exists documents;
create table documents (
    id          bigint generated always as identity primary key,
    content     text not null,
    category    text,
    embedding   vector(384)
);


create index on documents
    using ivfflat (embedding vector_cosine_ops)
    with (lists = 10);


alter table documents enable row level security;

drop policy if exists "demo_select" on documents;
drop policy if exists "demo_insert" on documents;
drop policy if exists "demo_delete" on documents;

create policy "demo_select" on documents for select using (true);
create policy "demo_insert" on documents for insert with check (true);
create policy "demo_delete" on documents for delete using (true);


create or replace function match_documents(
    query_embedding vector(384),
    match_count int default 5,
    similarity_threshold float default 0.0
)
returns table (
    id bigint,
    content text,
    category text,
    similarity float
)
language sql stable
as $$
    select
        documents.id,
        documents.content,
        documents.category,
        1 - (documents.embedding <=> query_embedding) as similarity
    from documents
    where 1 - (documents.embedding <=> query_embedding) >= similarity_threshold
    order by documents.embedding <=> query_embedding
    limit match_count;
$$;
