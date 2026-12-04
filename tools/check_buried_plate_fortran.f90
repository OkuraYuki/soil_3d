! Read the generated models with the actual legacy fixed-width formats.
program check_buried_plate
  implicit none
  character(len=1024) :: folder, volume_argument
  integer :: np, ne, a, b, i, j, nb, nr, nm, nxy, nz, nq, nt, mat
  integer, allocatable :: conn(:,:), ranges(:,:)
  real(8), allocatable :: xyz(:,:), props(:,:)
  real(8) :: fact, value, det, volume, expected_volume, u(3), v(3), w(3)
  call get_command_argument(1, folder)
  expected_volume=1728d0
  call get_command_argument(2, volume_argument)
  if (len_trim(volume_argument)>0) read(volume_argument,*) expected_volume
  open(15,file=trim(folder)//'/in.dat',status='old')
  read(15,'(4i8,f16.0)') np, ne, a, b, fact
  if (fact /= 1d0) stop 1
  allocate(conn(ne,4), xyz(np,3))
  read(15,'(8i8)') ((conn(i,j),j=1,4),i=1,ne)
  read(15,'(3f24.0)') ((xyz(i,j),j=1,3),i=1,np)
  close(15)
  if (minval(conn)<1 .or. maxval(conn)>np) stop 2
  volume=0d0
  do i=1,ne
    u=xyz(conn(i,2),:)-xyz(conn(i,1),:)
    v=xyz(conn(i,3),:)-xyz(conn(i,1),:)
    w=xyz(conn(i,4),:)-xyz(conn(i,1),:)
    det=u(1)*(v(2)*w(3)-v(3)*w(2))-u(2)*(v(1)*w(3)-v(3)*w(1))+u(3)*(v(1)*w(2)-v(2)*w(1))
    if (det<=0d0) stop 3
    volume=volume+det/6d0
  end do
  if (abs(volume-expected_volume)>1d-8*expected_volume) stop 4
  open(50,file=trim(folder)//'/thermo.dat',status='old')
  read(50,'(5i8)') nb,nr,nm,nxy,nz
  if (nb/=0 .or. nr/=7 .or. nm/=7 .or. nxy*nz/=np) stop 5
  allocate(ranges(nr,3),props(nm,5))
  do i=1,nr
    read(50,'(3i8)') ranges(i,:)
  end do
  if (ranges(1,1)/=1 .or. ranges(nr,2)/=ne) stop 6
  do i=2,nr
    if (ranges(i,1)/=ranges(i-1,2)+1) stop 7
  end do
  do i=1,nm
    read(50,'(5d16.0)') props(i,:)
  end do
  if (minval(props(:,1:4))<=0d0) stop 8
  read(50,'(i8)') nq
  if (nq/=0) stop 9
  close(50)
  open(51,file=trim(folder)//'/tmate.dat',status='old')
  read(51,'(i4)') nt
  if (nt/=2) stop 10
  do i=1,nt
    read(51,'(i4,e12.0)') mat,value
    if (mat/=i+3 .or. value/=real(i-1,8)) stop 11
  end do
  close(51)
  write(*,'(a,a,a,i0,a,i0,a,f12.6)') 'PASS ',trim(folder),' nodes=',np,' elements=',ne,' volume=',volume
end program
