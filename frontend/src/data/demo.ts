export interface Profile {
  id: string
  name: string
  age: number
  image: string
  online: boolean
  verified: boolean
  isNew?: boolean
  distance: number
  city: string
  about: string
  intention: string
  interests: string[]
  job: string
}

// Perfis e conversas inteiramente fictícios. As fotos são de banco de imagens.
export const profiles: Profile[] = [
  { id: 'ana', name: 'Ana', age: 26, image: '/images/ana.jpg', online: true, verified: true, isNew: true, distance: 3, city: 'São Paulo', about: 'Um café sem pressa, uma boa conversa e um lugar novo para conhecer. Gosto de gente que ri das próprias piadas. Se tiver uma indicação de filme, já temos assunto :)', intention: 'Aberta a conversar', interests: ['☕ Café', '🎵 Música', '🌊 Praia', '✈️ Viajar', '🎬 Cinema', '🐾 Animais'], job: 'Designer' },
  { id: 'julia', name: 'Júlia', age: 24, image: '/images/julia.jpg', online: true, verified: true, distance: 5, city: 'São Paulo', about: 'Colecionando bons momentos e carimbos no passaporte. Apaixonada por fotografia, dias de sol e descobrir restaurantes escondidos pela cidade.', intention: 'Um relacionamento', interests: ['📷 Fotografia', '✈️ Viajar', '🍝 Gastronomia', '🌅 Pôr do sol'], job: 'Arquiteta' },
  { id: 'marina', name: 'Marina', age: 28, image: '/images/marina.jpg', online: false, verified: true, distance: 7, city: 'São Paulo', about: 'A vida fica melhor com música ao vivo, livros pela metade e planos de última hora. Procurando alguém para dividir as pequenas coisas.', intention: 'Aberta a conversar', interests: ['📚 Livros', '🎸 Música ao vivo', '🍷 Vinho', '🧘 Yoga'], job: 'Publicitária' },
  { id: 'beatriz', name: 'Beatriz', age: 25, image: '/images/beatriz.jpg', online: true, verified: false, isNew: true, distance: 2, city: 'São Paulo', about: 'Mais trilhas, menos rotina. Sempre aceito um convite para tomar um café ou descobrir um cantinho novo da cidade.', intention: 'Conhecer gente nova', interests: ['🥾 Trilhas', '☕ Café', '🌿 Natureza', '🐕 Cachorros'], job: 'Veterinária' },
  { id: 'camila', name: 'Camila', age: 27, image: '/images/camila.jpg', online: false, verified: true, distance: 12, city: 'São Paulo', about: 'Entre um livro e uma viagem, sempre cabe uma boa conversa. Cozinhar para os amigos é minha linguagem do amor.', intention: 'Um relacionamento', interests: ['🍳 Cozinhar', '📚 Livros', '🎨 Arte', '✈️ Viajar'], job: 'Professora' },
  { id: 'isabela', name: 'Isabela', age: 23, image: '/images/isabela.jpg', online: true, verified: true, distance: 4, city: 'São Paulo', about: 'Carioca de coração, paulistana por escolha. Fã de domingos ao ar livre e playlists que duram a viagem inteira.', intention: 'Aberta a conversar', interests: ['🌊 Praia', '🎵 Música', '🚴 Pedalar', '🍕 Pizza'], job: 'Fotógrafa' },
  { id: 'laura', name: 'Laura', age: 29, image: '/images/laura.jpg', online: false, verified: true, distance: 9, city: 'São Paulo', about: 'Levo o trabalho a sério e a vida com leveza. Quero conhecer alguém que goste tanto de sair quanto de ficar em casa.', intention: 'Um relacionamento', interests: ['🎭 Teatro', '🍷 Vinho', '🐾 Animais', '🎬 Cinema'], job: 'Engenheira' },
]

export interface Message { id: string; text: string; own: boolean; time: string }
export interface Conversation { profileId: string; unread: number; messages: Message[] }

export const initialConversations: Conversation[] = [
  { profileId: 'julia', unread: 1, messages: [
    { id: 'j1', text: 'Oi! Vi que você também gosta de viajar 😊', own: false, time: '14:20' },
    { id: 'j2', text: 'Oi, Júlia! Sim! Estou sempre pensando no próximo destino.', own: true, time: '14:22' },
    { id: 'j3', text: 'Qual lugar você mais gostou de conhecer?', own: false, time: '14:23' },
  ] },
  { profileId: 'marina', unread: 0, messages: [
    { id: 'm1', text: 'Oi! Tudo bem? 👋', own: false, time: 'Ontem' },
    { id: 'm2', text: 'Tudo ótimo! Qual foi o último show que você foi?', own: true, time: 'Ontem' },
    { id: 'm3', text: 'Fui a um show incrível no fim de semana!', own: false, time: 'Ontem' },
  ] },
  { profileId: 'beatriz', unread: 0, messages: [
    { id: 'b1', text: 'Um café e uma boa conversa? ☕', own: false, time: 'Ontem' },
  ] },
]

export interface Filters { minAge: number; maxAge: number; distance: number; onlineOnly: boolean; verifiedOnly: boolean }
export const defaultFilters: Filters = { minAge: 18, maxAge: 40, distance: 50, onlineOnly: false, verifiedOnly: false }
